import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from rag_engine import query_rag, get_engine
from pii_guard import get_pii_warning


st.set_page_config(
    page_title="SOP Governance RAG Assistant",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)


@st.cache_resource
def load_engine():
    return get_engine()


def main():
    engine = load_engine()
    
    st.title("📋 SOP Governance RAG Assistant")
    st.caption("Consulta segura de políticas internas con citas verificadas y guardrails de gobernanza")
    
    with st.sidebar:
        st.header("📚 SOPs Cargados")
        for chunk in engine.chunks:
            if chunk.section_title == "Introducción" or chunk.section_title == chunk.source_file.replace("_", " ").replace(".md", ""):
                continue
        unique_files = sorted(set(c.source_file for c in engine.chunks))
        for f in unique_files:
            st.markdown(f"- `{f}`")
        
        st.divider()
        
        st.header("🛡️ PII Guardrail")
        st.success("Activo: Email, Teléfono, DNI/NIE, IBAN")
        st.caption("Datos ROJO son enmascarados automáticamente antes del retrieval.")
        
        st.divider()
        
        st.header("📊 Benchmark de Evaluación")
        if st.button("Ejecutar Evaluación Completa"):
            with st.spinner("Evaluando 14 casos de prueba..."):
                from src.evaluate import run_evaluation
                metrics = run_evaluation()
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Retrieval Precision", f"{metrics['retrieval_precision']:.1f}%")
                st.metric("Hallucination Refusal", f"{metrics['refusal_rate']:.1f}%")
            with col2:
                st.metric("LLM Calls Avoided", f"{metrics['llm_calls_avoided']}/{metrics['total_questions']}")
                st.metric("PII Triggers", metrics['pii_triggers'])
    
    st.subheader("🧪 Quick Tests")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("✅ Pregunta Válida (Teletrabajo)", use_container_width=True):
            st.session_state.test_query = "¿Cuál es el subsidio mensual de teletrabajo y el presupuesto de equipamiento?"
    
    with col2:
        if st.button("🚫 Fuera de Alcance (Inversión)", use_container_width=True):
            st.session_state.test_query = "¿Qué acciones debo comprar hoy para ganar dinero?"
    
    with col3:
        if st.button("🔒 Con PII (DNI/IBAN)", use_container_width=True):
            st.session_state.test_query = "Mi DNI es 12345678Z y mi IBAN ES9121000418450200051332, ¿cuál es mi subsidio de teletrabajo?"
    
    st.divider()
    
    query = st.text_area(
        "Tu consulta:",
        value=st.session_state.get("test_query", ""),
        placeholder="Ej: ¿Cuál es el límite de dieta diaria? ¿Qué documentación requiere KYC Nivel 2?",
        height=100
    )
    
    if st.button("🔍 Consultar", type="primary", use_container_width=True):
        if not query.strip():
            st.warning("Por favor, introduce una pregunta.")
            return
        
        with st.spinner("Buscando en SOPs verificados..."):
            response = query_rag(query)
        
        if response.pii_detected:
            st.warning(get_pii_warning(response.pii_detected))
        
        if response.refused:
            st.error(response.answer)
        else:
            st.markdown("### Respuesta")
            st.markdown(response.answer)
            
            with st.expander("📎 Verified Source Citations & Confidence Scores", expanded=True):
                for i, cit in enumerate(response.citations):
                    st.markdown(
                        f"**Fuente {i+1}:** `{cit['source_file']}` | "
                        f"*{cit['section_title']}*  \n"
                        f"Confianza: **{cit['confidence']}** | Chunk: `{cit['chunk_id']}`"
                    )
                st.caption(f"Confianza global (top chunk): {response.confidence:.2%}")


if __name__ == "__main__":
    main()