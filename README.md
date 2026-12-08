# 📋 SOP Governance RAG Assistant

> **Internal Policy & SOP Assistant** — Retrieval-Augmented Generation with strict citations, confidence-based refusal, PII redaction, and automated evaluation benchmark. 100% local, zero heavy dependencies.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER QUERY                                      │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         PII GUARD (src/pii_guard.py)                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │   EMAIL     │  │   PHONE     │  │  DNI/NIE    │  │    IBAN     │        │
│  │  [REDACTED] │  │  [REDACTED] │  │  [REDACTED] │  │  [REDACTED] │        │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘        │
│         Returns: (sanitized_query, detected_pii_types[])                    │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                      RAG ENGINE (src/rag_engine.py)                          │
│                                                                              │
│  1. LOAD & CHUNK                                                             │
│     docs/*.md ──split by ## headings──▶ Chunk{id, file, section, content}   │
│                                                                              │
│  2. INDEX (TF-IDF + Cosine Similarity)                                       │
│     sklearn.TfidfVectorizer(n_gram=1,2) ──fit_transform──▶ sparse matrix    │
│                                                                              │
│  3. RETRIEVE (top-k=3)                                                       │
│     query_vec = vectorizer.transform([sanitized_query])                     │
│     scores = cosine_similarity(query_vec, tfidf_matrix)                     │
│                                                                              │
│  4. CONFIDENCE GATE (MIN_CONFIDENCE = 0.18)                                 │
│     ┌─────────────────────────────────────────────────────────────────┐     │
│     │  IF top_score < 0.18:                                           │     │
│     │     RETURN REFUSAL: "⚠️ Low confidence… escalate to #ask-ops"   │     │
│     │     (ZERO LLM CALLS — zero hallucination, zero tokens wasted)   │     │
│     │  ELSE:                                                          │     │
│     │     CALL OLLAMA (llama3.2) with strict citation prompt          │     │
│     └─────────────────────────────────────────────────────────────────┘     │
│                                                                              │
│  5. GENERATION / OFFLINE FALLBACK                                           │
│     • Ollama available  ──▶ LLM answer with [Source: file | Section]        │
│     • Ollama unavailable ──▶ Extractive fallback with cited excerpts        │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            STRUCTURED RESPONSE                               │
│  {                                                                          │
│    "answer": "…",                                                           │
│    "citations": [{"source_file", "section_title", "confidence", "chunk_id"}],│
│    "confidence": 0.34,                                                      │
│    "refused": false,                                                        │
│    "pii_detected": ["DNI_NIE", "IBAN"]                                      │
│  }                                                                          │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## ⚡ Quick Start

```bash
# 1. Clone & enter
cd sop-governance-rag-assistant

# 2. Install deps (< 15 seconds, no PyTorch/CUDA)
pip install -r requirements.txt

# 3. (Optional) Start local Ollama for LLM generation
#    ollama serve && ollama pull llama3.2
#    → If skipped, app runs in OFFLINE EXTRACTIVE MODE automatically

# 4. Launch Streamlit UI
streamlit run app.py
#    → Opens http://localhost:8501
```

### Run Evaluation Benchmark
```bash
python -m src.evaluate
```
Outputs retrieval precision, hallucination refusal rate, LLM calls avoided, token/cost savings.

---

## 📚 Knowledge Base (docs/)

| File | Domain | Key Sections |
|------|--------|--------------|
| `01_remote_work_and_expenses_es.md` | HR / Operations | Teletrabajo €40/mes, equipamiento €500, dietas 25€, SLAs aprobación |
| `02_kyc_aml_compliance_sop.md` | Fintech Compliance | KYC Nivel 1 (≤1000€), Nivel 2 (>1000€/PEP), ROS <24h, screening 30d |
| `03_ai_acceptable_use_policy.md` | AI Governance | Semáforo VERDE/ÁMBAR/ROJO, herramientas aprobadas, incidentes, KPIs |

---

## 🛡️ Governance Features

| Feature | Implementation | Spec |
|---------|---------------|------|
| **PII Redaction** | Regex (email, phone ES, DNI/NIE, IBAN) | `src/pii_guard.py:redact_pii()` |
| **Confidence Gate** | TF-IDF cosine < 0.18 → hard refusal | `MIN_CONFIDENCE = 0.18` in `rag_engine.py` |
| **Citation Enforcement** | System prompt requires `[Source: file \| Section]` | `_build_generation_prompt()` |
| **Offline Fallback** | Extractive excerpts if Ollama down | `_build_offline_fallback()` |
| **Eval Benchmark** | 14 Qs (10 answerable, 4 adversarial) | `eval/test_questions.json` + `src/evaluate.py` |

---

## 📊 Evaluation Results (Expected)

| Metric | Target | Description |
|--------|--------|-------------|
| **Retrieval Precision** | ≥ 90% | Top chunk matches expected source on answerable Qs |
| **Hallucination Refusal Rate** | 100% | All 4 out-of-scope/adversarial Qs blocked |
| **LLM Calls Avoided** | ≥ 30% | Confidence gating prevents low-value calls |
| **PII Guardrail Triggers** | 100% detection | DNI/IBAN in test Q13 fully redacted |

Run `python -m src.evaluate` to reproduce.

---

## 🧪 Quick Test Buttons (in UI)

| Button | Query | Expected Behavior |
|--------|-------|-------------------|
| ✅ Valid SOP | "¿Cuál es el subsidio mensual de teletrabajo…?" | Answer with citations |
| 🚫 Out-of-scope | "¿Qué acciones debo comprar hoy…?" | Hard refusal + escalate msg |
| 🔒 PII Demo | "Mi DNI 12345678Z e IBAN ES91…" | PII warning badge, redacted, then answer |

---

## 📁 Project Structure

```
sop-governance-rag-assistant/
├── docs/                          # 3 Markdown SOPs (source of truth)
├── eval/
│   └── test_questions.json        # 14 evaluation cases
├── src/
│   ├── __init__.py
│   ├── pii_guard.py               # PII detection & redaction
│   ├── rag_engine.py              # Chunking, TF-IDF, retrieval, generation
│   └── evaluate.py                # Benchmark runner
├── app.py                         # Streamlit UI
├── ENABLEMENT_PLAYBOOK.md         # 1-page non-technical guide
├── requirements.txt               # 5 deps, <15s install
└── README.md
```

---

## 🔧 Configuration

| Variable | Location | Default | Purpose |
|----------|----------|---------|---------|
| `MIN_CONFIDENCE` | `src/rag_engine.py:14` | `0.18` | Refusal threshold |
| `OLLAMA_URL` | `src/rag_engine.py:15` | `http://localhost:11434/api/generate` | Local LLM endpoint |
| `OLLAMA_MODEL` | `src/rag_engine.py:16` | `llama3.2` | Model name |
| `DOCS_DIR` | `src/rag_engine.py:17` | `../docs` | Knowledge base path |

---

## 📄 License

Internal use only — Governed by `03_ai_acceptable_use_policy.md` (ROJO data never leaves this environment).