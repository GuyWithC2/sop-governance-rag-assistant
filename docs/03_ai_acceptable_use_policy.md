# Política de Uso Aceptable de IA Generativa

## 1. Propósito
Definir las reglas de uso de herramientas de IA generativa (LLMs, copilots, generadores de imagen/código) para proteger datos corporativos, de clientes y cumplir regulación (RGPD, Ley 15/2022, AI Act UE).

## 2. Clasificación de Datos (Semáforo)

### 🟢 VERDE - Uso Libre en Cualquier IA
Datos **públicos o anonimizados irreversiblemente**:
- Documentación pública de producto, blog posts, marketing aprobado
- Código open-source (licencias MIT, Apache 2.0, BSD)
- Datasets sintéticos o agregados sin riesgo de re-identificación
- Conocimiento general de dominio (ej. "qué es KYC", "cómo funciona RAG")

### 🟠 ÁMBAR - Solo IA Corporativa Aprobada (Ollama local, Azure OpenAI private endpoint)
Datos **internos no sensibles**:
- Código propietario interno (sin secretos, claves, PII)
- Documentos internos de arquitectura, diseño, post-mortems
- Métricas de negocio agregadas (sin PII ni datos financieros granulares)
- Comunicaciones internas sin datos de clientes

### 🔴 ROJO - PROHIBIDO en CUALQUIER IA (incluye local)
Datos **sensibles, regulados o identificativos**:
- **DNI/NIE/NIF** de empleados, clientes, proveedores
- **IBAN, números de tarjeta, datos bancarios**
- **Nombres completos + datos de contacto** de clientes (RGPD Art. 9)
- **Contraseñas, claves API, tokens, certificados, secretos**
- **Historiales médicos, datos biométricos, condenas penales**
- **Información privilegiada / inside information (MAR)**
- **Documentos legales bajo privilegio abogado-cliente**

## 3. Herramientas Aprobadas (Diciembre 2026)
| Herramienta | Entorno | Clasificación máx. | Aprobador |
|-------------|---------|-------------------|-----------|
| Ollama (llama3.2, mistral) | Local/On-prem | ÁMBAR | CISO |
| Azure OpenAI (GPT-4o private) | VNet corporativa | ÁMBAR | CTO + DPO |
| GitHub Copilot (Business) | IDE | ÁMBAR (solo código) | Engineering Lead |
| **ChatGPT, Claude, Gemini, Perplexity web** | **Público** | **SOLO VERDE** | — |

## 4. Reglas de Prompting Seguro
1. **Nunca** pegues datos ROJO en ningún prompt.
2. **Sustituye** datos ÁMBAR por placeholders: `[CLIENT_ID]`, `[IBAN_MASKED]`, `[AMOUNT_EUR]`.
3. **Verifica** la salida: la IA puede alucinar PII o secretos — revisa antes de commitear.
4. **Registra** uso de IA en PRs: `Co-Authored-By: AI <tool>`.

## 5. Incidentes y Reporte
- **Fuga de datos ROJO/ÁMBAR a IA pública**: Reportar a `security@empresa.es` en < 1h. DPO evalúa notificación AEPD (72h).
- **Código con secretos generado por IA**: Revocar secretos inmediatamente, rotar claves, post-mortem en 48h.

## 6. Formación Obligatoria
- Todos los empleados: curso "IA Segura en la Empresa" (30 min, anual).
- Equipos Engineering/Data/Compliance: taller avanzado "Prompting Seguro y Evaluación de Riesgo" (2h, semestral).

## 7. Gobernanza y KPIs
- **KPI 1**: % empleados formados (objetivo: 100% en 30 días de alta).
- **KPI 2**: Incidentes de fuga de datos IA/mes (objetivo: 0).
- **KPI 3**: % PRs con revisión de salida IA (objetivo: 100% en código ÁMBAR).
- **Revisión trimestral** por Comité de Gobernanza IA (CISO, DPO, CTO, Legal).