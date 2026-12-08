# 🎯 ENABLEMENT PLAYBOOK — SOP Governance RAG Assistant
*Guía rápida para empleados no técnicos (RR.HH., Operaciones, Compliance Fintech)*

---

## 🚀 Cómo empezar
1. Abre la app: `streamlit run app.py`
2. Escribe tu pregunta en lenguaje natural
3. Revisa la respuesta **y siempre verifica las citas** (panel expandible)

---

## ✍️ Cómo escribir prompts efectivos

| ❌ Malo | ✅ Bueno | Por qué |
|---------|----------|---------|
| "gastos" | "¿Cuál es el límite de dieta diaria para desplazamientos?" | Específico → mejor retrieval |
| "KYC" | "¿Qué documentos pide el onboarding Nivel 2 para empresas?" | Contexto → sección correcta |
| "teletrabajo dinero" | "Subsidio mensual y presupuesto equipamiento teletrabajo" | Términos del SOP → match exacto |

**Regla de oro:** Usa las **palabras exactas de los SOPs** (ej. "dieta diaria", "onboarding reforzado", "clasificación ámbar").

---

## 🚦 Reglas de Privacidad — Semáforo de Datos

| Clasificación | Qué incluye | ¿Puedo ponerlo en el chat? |
|--------------|-------------|---------------------------|
| 🟢 **VERDE** | Docs públicos, código open-source, conocimiento general | ✅ Sí, libre |
| 🟠 **ÁMBAR** | Código interno, arquitectura, métricas agregadas | ✅ Solo en esta app (Ollama local) |
| 🔴 **ROJO** | **DNI/NIE, IBAN, nombres clientes, contraseñas, secretos, datos médicos** | ❌ **NUNCA** — se enmascaran auto. |

> **Si ves ⚠️ "Governance Guardrail Activado"**: Tu consulta tenía datos ROJO. El sistema los enmascaró. **No vuelvas a escribirlos.**

---

## 🚨 Cuándo escalar a humano

La app **se niega a responder** (y te lo dice) cuando:
- Confianza < 18% → *"Low confidence match… escalate to #ask-ops-compliance"*
- Pregunta fuera de ámbito (inversiones, consejos médicos, evasión KYC)
- No hay cobertura en los 3 SOPs cargados

**En esos casos:** Canal `#ask-ops-compliance` en Slack o email `compliance@empresa.es`

---

## 📈 KPIs de Gobernanza (que revisamos trimestralmente)

| KPI | Objetivo | Dónde se ve |
|-----|----------|-------------|
| % empleados formados en "IA Segura" | 100% a 30 días | HR LMS |
| Fugas de datos ROJO/ÁMBAR a IA pública | 0 / mes | Sidebar → "PII Guardrail" |
| % consultas con citas verificadas | 100% | Panel de citas en cada respuesta |
| LLM calls evitados por confidence gating | > 30% | Sidebar → "Benchmark" |

---

## 🆘 Soporte
- **Bugs / sugerencias:** `#sop-rag-support` en Slack
- **Urgente (fuga datos):** `security@empresa.es` (respuesta < 1h)
- **Doc actualizada:** Pide a tu manager que notifique a `ops-docs@empresa.es`

---

*Versión 1.0 — Diciembre 2026 — Comité Gobernanza IA (CISO, DPO, CTO, Legal)*