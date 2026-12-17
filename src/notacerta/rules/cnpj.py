"""CNPJ validation rules for NT 2025.002 v1.60 (alphanumeric CNPJ since Jul 2026)."""

from lxml import etree

from notacerta.rules.models import RuleResult, Severity, rule

NS = {"nfe": "http://www.portalfiscal.inf.br/nfe"}


def _find_text(element: etree._Element, xpath: str) -> str | None:
    """Find text content of an element using XPath with namespace."""
    result = element.xpath(xpath, namespaces=NS)
    if result:
        return result[0].text if hasattr(result[0], "text") else str(result[0])
    return None


def _calculate_cnpj_check_digits(cnpj_base: str) -> tuple[int, int]:
    """Calculate the two check digits for a CNPJ (12 base digits).

    Works for both traditional (14 digits) and alphanumeric CNPJ.
    For alphanumeric, letters in positions 9-12 (0-indexed 8-11) are converted:
    A=10, B=11, ..., Z=35
    """
    # First check digit weights: 5,4,3,2,9,8,7,6,5,4,3,2
    weights1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    # Second check digit weights: 6,5,4,3,2,9,8,7,6,5,4,3,2
    weights2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]

    def char_to_value(c: str) -> int:
        if c.isdigit():
            return int(c)
        return ord(c.upper()) - ord("A") + 10

    # Calculate first check digit
    sum1 = sum(char_to_value(cnpj_base[i]) * weights1[i] for i in range(12))
    digit1 = 11 - (sum1 % 11)
    if digit1 >= 10:
        digit1 = 0

    # Calculate second check digit
    cnpj_with_digit1 = cnpj_base + str(digit1)
    sum2 = sum(char_to_value(cnpj_with_digit1[i]) * weights2[i] for i in range(13))
    digit2 = 11 - (sum2 % 11)
    if digit2 >= 10:
        digit2 = 0

    return digit1, digit2


def _validate_cnpj(cnpj: str) -> tuple[bool, str]:
    """Validate CNPJ format and check digits.

    Returns (is_valid, message).
    Accepts both traditional 14-digit and alphanumeric CNPJ.
    """
    cnpj = cnpj.strip().replace(".", "").replace("/", "").replace("-", "")

    if len(cnpj) != 14:
        return False, f"CNPJ deve ter 14 caracteres (encontrado {len(cnpj)})"

    # Check if all characters are valid (digits or letters A-Z in positions 8-11)
    for i, c in enumerate(cnpj):
        if i in (8, 9, 10, 11):  # Positions 9-12 (1-indexed) can be alphanumeric
            if not (c.isdigit() or ("A" <= c.upper() <= "Z")):
                return False, f"Caractere inválido na posição {i + 1}: '{c}'"
        elif not c.isdigit():
            return False, f"Caractere inválido na posição {i + 1}: '{c}' (deve ser dígito)"

    base = cnpj[:12]
    expected_d1, expected_d2 = _calculate_cnpj_check_digits(base)
    actual_d1 = int(cnpj[12]) if cnpj[12].isdigit() else ord(cnpj[12].upper()) - ord("A") + 10
    actual_d2 = int(cnpj[13]) if cnpj[13].isdigit() else ord(cnpj[13].upper()) - ord("A") + 10

    if actual_d1 != expected_d1:
        return (
            False,
            f"Primeiro dígito verificador inválido (esperado {expected_d1}, encontrado {actual_d1})",
        )
    if actual_d2 != expected_d2:
        return (
            False,
            f"Segundo dígito verificador inválido (esperado {expected_d2}, encontrado {actual_d2})",
        )

    return True, "CNPJ válido"


@rule("CNPJ_001", Severity.ERROR)
def rule_cnpj_001_alphanumeric_acceptance(element: etree._Element) -> list[RuleResult]:
    """CNPJ_001: Emit and Dest CNPJ fields accept alphanumeric (letters in positions 9-12)."""
    errors = []

    # Check emit CNPJ
    emit_cnpj = _find_text(element, ".//nfe:emit/nfe:CNPJ")
    if emit_cnpj:
        is_valid, msg = _validate_cnpj(emit_cnpj)
        errors.append(
            RuleResult(
                rule_id="CNPJ_001",
                passed=is_valid,
                message=f"Emitente CNPJ: {msg}",
                severity=Severity.ERROR if not is_valid else Severity.INFO,
                xpath="//emit/CNPJ",
                found=emit_cnpj if not is_valid else None,
            )
        )

    # Check dest CNPJ
    dest_cnpj = _find_text(element, ".//nfe:dest/nfe:CNPJ")
    if dest_cnpj:
        is_valid, msg = _validate_cnpj(dest_cnpj)
        errors.append(
            RuleResult(
                rule_id="CNPJ_001",
                passed=is_valid,
                message=f"Destinatário CNPJ: {msg}",
                severity=Severity.ERROR if not is_valid else Severity.INFO,
                xpath="//dest/CNPJ",
                found=dest_cnpj if not is_valid else None,
            )
        )

    if not emit_cnpj and not dest_cnpj:
        errors.append(
            RuleResult(
                rule_id="CNPJ_001",
                passed=False,
                message="Nenhum CNPJ encontrado (emit ou dest)",
                severity=Severity.ERROR,
                xpath="//emit/CNPJ | //dest/CNPJ",
            )
        )

    return errors


@rule("CNPJ_002", Severity.ERROR)
def rule_cnpj_002_check_digits(element: etree._Element) -> list[RuleResult]:
    """CNPJ_002: CNPJ check digits must be valid for both traditional and alphanumeric formats."""
    # This is essentially the same validation as CNPJ_001 but with focus on check digits
    # We'll check specifically the check digit calculation
    errors = []

    for field_name, xpath in [
        ("Emitente", ".//nfe:emit/nfe:CNPJ"),
        ("Destinatário", ".//nfe:dest/nfe:CNPJ"),
    ]:
        cnpj = _find_text(element, xpath)
        if cnpj:
            cnpj_clean = cnpj.strip().replace(".", "").replace("/", "").replace("-", "")
            if len(cnpj_clean) == 14:
                base = cnpj_clean[:12]
                expected_d1, expected_d2 = _calculate_cnpj_check_digits(base)
                actual_d1_char = cnpj_clean[12]
                actual_d2_char = cnpj_clean[13]

                actual_d1 = (
                    int(actual_d1_char)
                    if actual_d1_char.isdigit()
                    else ord(actual_d1_char.upper()) - ord("A") + 10
                )
                actual_d2 = (
                    int(actual_d2_char)
                    if actual_d2_char.isdigit()
                    else ord(actual_d2_char.upper()) - ord("A") + 10
                )

                d1_ok = actual_d1 == expected_d1
                d2_ok = actual_d2 == expected_d2
                passed = d1_ok and d2_ok

                errors.append(
                    RuleResult(
                        rule_id="CNPJ_002",
                        passed=passed,
                        message=(
                            f"{field_name} CNPJ dígitos verificadores válidos"
                            if passed
                            else f"{field_name} CNPJ dígitos verificadores inválidos (esperado {expected_d1}{expected_d2}, encontrado {actual_d1}{actual_d2})"
                        ),
                        severity=Severity.ERROR if not passed else Severity.INFO,
                        xpath=xpath,
                        expected=f"{expected_d1}{expected_d2}",
                        found=f"{actual_d1}{actual_d2}" if not passed else None,
                    )
                )

    return errors
