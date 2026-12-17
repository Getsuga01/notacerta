"""IBS/CBS rules for NT 2025.002 v1.60."""

from decimal import ROUND_HALF_UP, Decimal

from lxml import etree

from notacerta.rules.models import RuleResult, Severity, rule

NS = {"nfe": "http://www.portalfiscal.inf.br/nfe"}


def _find_text(element: etree._Element, xpath: str) -> str | None:
    """Find text content of an element using XPath with namespace."""
    result = element.xpath(xpath, namespaces=NS)
    if result:
        return result[0].text if hasattr(result[0], "text") else str(result[0])
    return None


def _find_decimal(element: etree._Element, xpath: str) -> Decimal | None:
    """Find and parse decimal value from element."""
    text = _find_text(element, xpath)
    if text is not None:
        try:
            return Decimal(text)
        except Exception:
            return None
    return None


def _quantize(value: Decimal) -> Decimal:
    """Quantize to 2 decimal places."""
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@rule("IBS_001", Severity.ERROR)
def rule_ibs_001_vibs_present(element: etree._Element) -> list[RuleResult]:
    """IBS_001: vIBS field must be present in imposto/ICMS/IBS."""
    # Check each det/imposto for IBS/vIBS
    det_elements = element.xpath(".//nfe:det", namespaces=NS)
    errors = []

    for i, det in enumerate(det_elements, 1):
        vibs = _find_text(det, ".//nfe:imposto/nfe:IBS/nfe:vIBS")
        if vibs is None:
            errors.append(
                RuleResult(
                    rule_id="IBS_001",
                    passed=False,
                    message=f"Item {i}: Campo vIBS ausente no IBS",
                    severity=Severity.ERROR,
                    xpath=f"//det[{i}]/imposto/IBS/vIBS",
                )
            )
        else:
            errors.append(
                RuleResult(
                    rule_id="IBS_001",
                    passed=True,
                    message=f"Item {i}: Campo vIBS presente",
                    severity=Severity.INFO,
                    xpath=f"//det[{i}]/imposto/IBS/vIBS",
                )
            )

    # If no items, check at least one
    if not det_elements:
        errors.append(
            RuleResult(
                rule_id="IBS_001",
                passed=False,
                message="Nenhum item (det) encontrado na NF-e",
                severity=Severity.ERROR,
                xpath="//det",
            )
        )

    return errors


@rule("IBS_002", Severity.ERROR)
def rule_ibs_002_vibs_calculation(element: etree._Element) -> list[RuleResult]:
    """IBS_002: vIBS = vBC_IBS * pIBS / 100."""
    det_elements = element.xpath(".//nfe:det", namespaces=NS)
    errors = []

    for i, det in enumerate(det_elements, 1):
        vBC_IBS = _find_decimal(det, ".//nfe:imposto/nfe:IBS/nfe:vBC_IBS")
        pIBS = _find_decimal(det, ".//nfe:imposto/nfe:IBS/nfe:pIBS")
        vIBS = _find_decimal(det, ".//nfe:imposto/nfe:IBS/nfe:vIBS")

        if vBC_IBS is None or pIBS is None or vIBS is None:
            errors.append(
                RuleResult(
                    rule_id="IBS_002",
                    passed=False,
                    message=f"Item {i}: Campos necessários para cálculo do IBS ausentes (vBC_IBS, pIBS, vIBS)",
                    severity=Severity.ERROR,
                    xpath=f"//det[{i}]/imposto/IBS",
                )
            )
            continue

        expected = _quantize(vBC_IBS * pIBS / Decimal("100"))
        passed = _quantize(vIBS) == expected

        errors.append(
            RuleResult(
                rule_id="IBS_002",
                passed=passed,
                message=(
                    f"Item {i}: vIBS correto (vBC_IBS * pIBS / 100 = {expected})"
                    if passed
                    else f"Item {i}: vIBS incorreto. Esperado: {expected}, Encontrado: {vIBS}"
                ),
                severity=Severity.ERROR if not passed else Severity.INFO,
                xpath=f"//det[{i}]/imposto/IBS/vIBS",
                expected=str(expected),
                found=str(vIBS) if not passed else None,
            )
        )

    if not det_elements:
        errors.append(
            RuleResult(
                rule_id="IBS_002",
                passed=False,
                message="Nenhum item (det) encontrado na NF-e",
                severity=Severity.ERROR,
                xpath="//det",
            )
        )

    return errors


@rule("CBS_001", Severity.ERROR)
def rule_cbs_001_vcbs_present(element: etree._Element) -> list[RuleResult]:
    """CBS_001: vCBS field must be present in imposto/ICMS/CBS."""
    det_elements = element.xpath(".//nfe:det", namespaces=NS)
    errors = []

    for i, det in enumerate(det_elements, 1):
        vcbs = _find_text(det, ".//nfe:imposto/nfe:CBS/nfe:vCBS")
        if vcbs is None:
            errors.append(
                RuleResult(
                    rule_id="CBS_001",
                    passed=False,
                    message=f"Item {i}: Campo vCBS ausente no CBS",
                    severity=Severity.ERROR,
                    xpath=f"//det[{i}]/imposto/CBS/vCBS",
                )
            )
        else:
            errors.append(
                RuleResult(
                    rule_id="CBS_001",
                    passed=True,
                    message=f"Item {i}: Campo vCBS presente",
                    severity=Severity.INFO,
                    xpath=f"//det[{i}]/imposto/CBS/vCBS",
                )
            )

    if not det_elements:
        errors.append(
            RuleResult(
                rule_id="CBS_001",
                passed=False,
                message="Nenhum item (det) encontrado na NF-e",
                severity=Severity.ERROR,
                xpath="//det",
            )
        )

    return errors


@rule("CBS_002", Severity.ERROR)
def rule_cbs_002_vcbs_calculation(element: etree._Element) -> list[RuleResult]:
    """CBS_002: vCBS = vBC_CBS * pCBS / 100."""
    det_elements = element.xpath(".//nfe:det", namespaces=NS)
    errors = []

    for i, det in enumerate(det_elements, 1):
        vBC_CBS = _find_decimal(det, ".//nfe:imposto/nfe:CBS/nfe:vBC_CBS")
        pCBS = _find_decimal(det, ".//nfe:imposto/nfe:CBS/nfe:pCBS")
        vCBS = _find_decimal(det, ".//nfe:imposto/nfe:CBS/nfe:vCBS")

        if vBC_CBS is None or pCBS is None or vCBS is None:
            errors.append(
                RuleResult(
                    rule_id="CBS_002",
                    passed=False,
                    message=f"Item {i}: Campos necessários para cálculo do CBS ausentes (vBC_CBS, pCBS, vCBS)",
                    severity=Severity.ERROR,
                    xpath=f"//det[{i}]/imposto/CBS",
                )
            )
            continue

        expected = _quantize(vBC_CBS * pCBS / Decimal("100"))
        passed = _quantize(vCBS) == expected

        errors.append(
            RuleResult(
                rule_id="CBS_002",
                passed=passed,
                message=(
                    f"Item {i}: vCBS correto (vBC_CBS * pCBS / 100 = {expected})"
                    if passed
                    else f"Item {i}: vCBS incorreto. Esperado: {expected}, Encontrado: {vCBS}"
                ),
                severity=Severity.ERROR if not passed else Severity.INFO,
                xpath=f"//det[{i}]/imposto/CBS/vCBS",
                expected=str(expected),
                found=str(vCBS) if not passed else None,
            )
        )

    if not det_elements:
        errors.append(
            RuleResult(
                rule_id="CBS_002",
                passed=False,
                message="Nenhum item (det) encontrado na NF-e",
                severity=Severity.ERROR,
                xpath="//det",
            )
        )

    return errors
