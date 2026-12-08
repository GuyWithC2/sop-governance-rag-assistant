# SOP: KYC/AML Cumplimiento y Onboarding de Clientes

## 1. Objetivo
Procedimiento estandarizado para la verificación de identidad (KYC) y prevención de blanqueo de capitales (AML) en el onboarding de clientes personas físicas y jurídicas.

## 2. Niveles de Verificación KYC

### Nivel 1 - Onboarding Estándar (Límite: 1.000 €/mes)
**Aplicable a:** Personas físicas residentes en España con operaciones ≤ 1.000 €/mes.
**Documentación requerida:**
- DNI/NIE vigente (anverso y reverso)
- Selfie con documento (liveness check)
- Comprobante de domicilio (recibo servicios ≤ 3 meses)
- Declaración de origen de fondos (formulario simplificado)

**Verificación automática:** Validación OCR + lista de sanciones (World-Check, OFAC, UE) en < 5 min.

### Nivel 2 - Onboarding Reforzado (Límite: > 1.000 €/mes o Alto Riesgo)
**Aplicable a:** Personas jurídicas, no residentes, PEP, o volumen > 1.000 €/mes.
**Documentación adicional:**
- Escritura de constitución y poderes (personas jurídicas)
- Estructura accionarial hasta UBO (beneficiario efectivo ≥ 25%)
- Certificado de antecedentes penales (no residentes)
- Estados financieros últimos 2 años (empresas)
- Referencia bancaria original

**Verificación manual:** Analista Compliance revisa en 24-48h. Escalación a MLRO si alertas.

## 3. Detección de PEP y Listas de Sanciones
- **Screening obligatorio** en onboarding y cada 30 días (batch nocturno).
- **Coincidencia PEP/Sanciones**: Bloqueo automático de la cuenta → Escalación a MLRO en < 2h.
- **Resolución**: MLRO decide en 24h: (a) Rechazar cliente, (b) Aceptar con monitoreo reforzado, (c) Reportar a SEPBLAC.

## 4. Reporte de Operaciones Sospechosas (ROS)
**Umbrales de alerta automática:**
- Retiradas de efectivo > 3.000 € en 24h
- Transferencias a paraísos fiscales (lista UE) > 5.000 €
- Estructuración (fraccionamiento) detectada por motor de reglas
- Inconsistencia declarada vs. comportamiento real

**Procedimiento:**
1. Analista genera ROS interno en < 4h laborables
2. MLRO valida y envía a SEPBLAC en < 24h desde detección
3. Congelación preventiva de operativa si riesgo inminente
4. Trazabilidad completa en sistema (auditoría 5 años)

## 5. Monitoreo Continuo
- Re-scoring mensual de riesgo (modelo interno + listas actualizadas)
- Revisión anual obligatoria para Nivel 2
- Baja automática tras 12 meses inactividad (salvo oposiciónexpresa)