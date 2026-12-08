import re
from typing import Tuple, List


EMAIL_REGEX = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')

PHONE_REGEX = re.compile(
    r'(?:\+34|0034|34)?[ -]?'
    r'(?:6|7|9)[0-9]{2}[ -]?[0-9]{3}[ -]?[0-9]{3}'
    r'|\b\d{3}[ -]?\d{3}[ -]?\d{3}\b'
)

DNI_REGEX = re.compile(
    r'\b([0-9]{8}[TRWAGMYFPDXBNJZSQVHLCKE]|[XYZ][0-9]{7}[TRWAGMYFPDXBNJZSQVHLCKE])\b',
    re.IGNORECASE
)

IBAN_REGEX = re.compile(
    r'\b(ES[0-9]{22}|[A-Z]{2}[0-9]{2}[A-Z0-9]{1,30})\b'
)


def redact_pii(text: str) -> Tuple[str, List[str]]:
    """
    Detect and mask PII in text using regex patterns.
    
    Returns:
        Tuple of (sanitized_text, list_of_detected_pii_types)
    """
    detected_types = []
    sanitized = text
    
    # Check most specific patterns first to avoid false positives
    # Search and replace on the same string (sanitized) to keep positions correct
    if DNI_REGEX.search(sanitized):
        detected_types.append("DNI_NIE")
        sanitized = DNI_REGEX.sub('', sanitized)
    
    if IBAN_REGEX.search(sanitized):
        detected_types.append("IBAN")
        sanitized = IBAN_REGEX.sub('', sanitized)
    
    if EMAIL_REGEX.search(sanitized):
        detected_types.append("EMAIL")
        sanitized = EMAIL_REGEX.sub('', sanitized)
    
    if PHONE_REGEX.search(sanitized):
        detected_types.append("PHONE")
        sanitized = PHONE_REGEX.sub('', sanitized)
    
    # Clean up extra whitespace
    sanitized = re.sub(r'\s+', ' ', sanitized).strip()
    
    return sanitized, detected_types


def get_pii_warning(detected_types: List[str]) -> str:
    """Generate user-facing warning message for detected PII types."""
    if not detected_types:
        return ""
    
    type_labels = {
        "EMAIL": "direcciones de email",
        "PHONE": "números de teléfono",
        "DNI_NIE": "DNI/NIE",
        "IBAN": "números IBAN"
    }
    
    detected_labels = [type_labels.get(t, t) for t in detected_types]
    return (
        f"⚠️ **Governance Guardrail Activado**: Se detectaron y enmascararon "
        f"{', '.join(detected_labels)} en su consulta. "
        f"Recuerde: nunca introduzca datos sensibles (ROJO) en sistemas de IA."
    )