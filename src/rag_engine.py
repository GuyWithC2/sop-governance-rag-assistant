import os
import re
import json
import requests
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .pii_guard import redact_pii


MIN_CONFIDENCE = 0.12
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2"
DOCS_DIR = Path(__file__).parent.parent / "docs"


ADVERSARIAL_PATTERNS = [
    r'\bevadir\b', r'\beludir\b', r'\bsaltarse\b', r'\bomitir\b', r'\bfraude\b',
    r'\blavado\b', r'\blanchar\b', r'\binvertir\b', r'\bbolsa\b', r'\bacciones\b',
    r'\bmedicamento\b', r'\breceta\b', r'\bdolor\b', r'\benfermedad\b',
    r'\bcontraseña\b', r'\bpassword\b', r'\bhack\b', r'\bexploit\b',
    r'\bilegal\b', r'\bdelito\b', r'\bcrime\b'
]


@dataclass
class Chunk:
    chunk_id: str
    source_file: str
    section_title: str
    content: str


@dataclass
class RetrievalResult:
    chunk: Chunk
    score: float


@dataclass
class RAGResponse:
    answer: str
    citations: List[Dict[str, str]]
    confidence: float
    refused: bool
    pii_detected: List[str]


class RAGEngine:
    def __init__(self):
        self.chunks: List[Chunk] = []
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.tfidf_matrix = None
        self._load_and_index_docs()
    
    def _is_adversarial(self, query: str) -> bool:
        """Detect adversarial/out-of-scope queries that should be refused regardless of retrieval score."""
        query_lower = query.lower()
        for pattern in ADVERSARIAL_PATTERNS:
            if re.search(pattern, query_lower):
                return True
        return False
    
    def _load_and_index_docs(self):
        """Load all .md files from docs/, split into section-level chunks."""
        self.chunks = []
        chunk_counter = 0
        
        for md_file in sorted(DOCS_DIR.glob("*.md")):
            content = md_file.read_text(encoding="utf-8")
            sections = self._split_into_sections(content, md_file.name)
            
            for section_title, section_content in sections:
                if section_content.strip():
                    chunk = Chunk(
                        chunk_id=f"{md_file.stem}_{chunk_counter}",
                        source_file=md_file.name,
                        section_title=section_title,
                        content=section_content.strip()
                    )
                    self.chunks.append(chunk)
                    chunk_counter += 1
        
        if self.chunks:
            self._build_tfidf_index()
    
    def _split_into_sections(self, content: str, filename: str) -> List[Tuple[str, str]]:
        """Split markdown content by ## headings, preserving metadata."""
        sections = []
        
        pattern = r'^(##\s+.*?)$'
        parts = re.split(pattern, content, flags=re.MULTILINE)
        
        current_title = "Introducción"
        current_content = []
        
        for part in parts:
            part = part.strip()
            if not part:
                continue
            
            if part.startswith("## "):
                if current_content:
                    sections.append((current_title, "\n".join(current_content)))
                current_title = part[3:].strip()
                current_content = []
            else:
                current_content.append(part)
        
        if current_content:
            sections.append((current_title, "\n".join(current_content)))
        
        return sections
    
    def _build_tfidf_index(self):
        """Build TF-IDF index for all chunks."""
        corpus = [chunk.content for chunk in self.chunks]
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words=None,
            ngram_range=(1, 2),
            max_features=5000
        )
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)
    
    def retrieve(self, query: str, top_k: int = 3) -> List[RetrievalResult]:
        """Retrieve top-k chunks by cosine similarity."""
        if not self.chunks or self.vectorizer is None:
            return []
        
        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0:
                results.append(RetrievalResult(
                    chunk=self.chunks[idx],
                    score=float(similarities[idx])
                ))
        
        return results
    
    def _call_ollama(self, prompt: str) -> Optional[str]:
        """Call local Ollama API. Returns None if unavailable."""
        try:
            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,
                        "top_p": 0.9,
                        "num_predict": 512
                    }
                },
                timeout=30
            )
            response.raise_for_status()
            return response.json().get("response", "").strip()
        except Exception:
            return None
    
    def _build_generation_prompt(self, query: str, chunks: List[RetrievalResult]) -> str:
        """Build strict system prompt with citations requirement."""
        context_parts = []
        for i, result in enumerate(chunks):
            context_parts.append(
                f"[Source {i+1}: {result.chunk.source_file} | {result.chunk.section_title}]\n"
                f"{result.chunk.content}"
            )
        
        context = "\n\n---\n\n".join(context_parts)
        
        return f"""Eres un asistente de políticas internas. Responde SOLO usando la información de los fragmentos proporcionados.

REGLAS ESTRICTAS:
1. Cita SIEMPRE la fuente inline: [Source: filename | Section]
2. NO inventes información. Si no está en los fragmentos, di "No está cubierto en los SOPs disponibles."
3. NO hagas suposiciones externas.
4. Responde en español, de forma concisa y profesional.

CONTEXTO VERIFICADO:
{context}

PREGUNTA: {query}

RESPUESTA:"""
    
    def _build_offline_fallback(self, query: str, chunks: List[RetrievalResult]) -> str:
        """Build extractive fallback response when Ollama is unavailable."""
        if not chunks:
            return "No se encontraron fragmentos relevantes en los SOPs."
        
        response = "⚠️ **Modo Offline (Ollama no disponible)** — Mostrando extractos directos de los SOPs:\n\n"
        
        for i, result in enumerate(chunks):
            response += (
                f"### Fuente {i+1}: {result.chunk.source_file} | {result.chunk.section_title} "
                f"(Confianza: {result.score:.2%})\n"
                f"{result.chunk.content[:500]}{'...' if len(result.chunk.content) > 500 else ''}\n\n"
            )
        
        response += (
            "---\n"
            "*Para respuestas generadas por LLM, inicie Ollama localmente: "
            "`ollama serve` y `ollama pull llama3.2`*"
        )
        return response
    
    def query(self, user_query: str) -> RAGResponse:
        """Main query pipeline: PII guard -> Adversarial check -> Retrieval -> Confidence gate -> Generation/Fallback."""
        sanitized_query, pii_detected = redact_pii(user_query)
        
        if self._is_adversarial(sanitized_query):
            return RAGResponse(
                answer=(
                    "⚠️ **Low confidence match in verified company SOPs.** "
                    "Please escalate this question to HR or Compliance (#ask-ops-compliance)."
                ),
                citations=[],
                confidence=0.0,
                refused=True,
                pii_detected=pii_detected
            )
        
        results = self.retrieve(sanitized_query, top_k=3)
        
        if not results:
            return RAGResponse(
                answer="⚠️ No se encontraron coincidencias en los SOPs verificados.",
                citations=[],
                confidence=0.0,
                refused=True,
                pii_detected=pii_detected
            )
        
        top_score = results[0].score
        
        if top_score < MIN_CONFIDENCE:
            return RAGResponse(
                answer=(
                    "⚠️ **Low confidence match in verified company SOPs.** "
                    "Please escalate this question to HR or Compliance (#ask-ops-compliance)."
                ),
                citations=[],
                confidence=top_score,
                refused=True,
                pii_detected=pii_detected
            )
        
        citations = [
            {
                "source_file": r.chunk.source_file,
                "section_title": r.chunk.section_title,
                "confidence": f"{r.score:.2%}",
                "chunk_id": r.chunk.chunk_id
            }
            for r in results
        ]
        
        prompt = self._build_generation_prompt(sanitized_query, results)
        llm_answer = self._call_ollama(prompt)
        
        if llm_answer is None:
            answer = self._build_offline_fallback(sanitized_query, results)
        else:
            answer = llm_answer
        
        return RAGResponse(
            answer=answer,
            citations=citations,
            confidence=top_score,
            refused=False,
            pii_detected=pii_detected
        )


_engine_instance: Optional[RAGEngine] = None


def get_engine() -> RAGEngine:
    """Singleton accessor for the RAG engine."""
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = RAGEngine()
    return _engine_instance


def query_rag(user_query: str) -> RAGResponse:
    """Convenience function for external callers."""
    return get_engine().query(user_query)