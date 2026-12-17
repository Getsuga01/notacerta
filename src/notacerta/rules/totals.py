"""Totals rules for NT 2025.002 v1.60."""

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


@rule("TOTAL_001", Severity.ERROR)
def rule_total_001_vnf_calculation(element: etree._Element) -> list[RuleResult]:
    """TOTAL_001: vNF = vProd + vFrete + vSeg + vDesc + vOutro - vDescSubtot."""
    errors = []

    # Get total values from ICMSTot
    vProd = _find_decimal(element, ".//nfe:total/nfe:ICMSTot/nfe:vProd")
    vFrete = _find_decimal(element, ".//nfe:total/nfe:ICMSTot/nfe:vFrete")
    vSeg = _find_decimal(element, ".//nfe:total/nfe:ICMSTot/nfe:vSeg")
    vDesc = _find_decimal(element, ".//nfe:total/nfe:ICMSTot/nfe:vDesc")
    vOutro = _find_decimal(element, ".//nfe:total/nfe:ICMSTot/nfe:vOutro")
    vDescSubtot = _find_decimal(element, ".//nfe:total/nfe:ICMSTot/nfe:vDescSubtot")
    vNF = _find_decimal(element, ".//nfe:total/nfe:ICMSTot/nfe:vNF")

    # Default missing values to 0
    vProd = vProd or Decimal("0")
    vFrete = vFrete or Decimal("0")
    vSeg = vSeg or Decimal("0")
    vDesc = vDesc or Decimal("0")
    vOutro = vOutro or Decimal("0")
    vDescSubtot = vDescSubtot or Decimal("0")

    if vNF is None:
        errors.append(
            RuleResult(
                rule_id="TOTAL_001",
                passed=False,
                message="Campo vNF ausente no total/ICMSTot",
                severity=Severity.ERROR,
                xpath="//total/ICMSTot/vNF",
            )
        )
        return errors

    expected = _quantize(vProd + vFrete + vSeg + vDesc + vOutro - vDescSubtot)
    passed = _quantize(vNF) == expected

    errors.append(
        RuleResult(
            rule_id="TOTAL_001",
            passed=passed,
            message=(
                f"Total vNF correto: vProd({vProd}) + vFrete({vFrete}) + vSeg({vSeg}) + vDesc({vDesc}) + vOutro({vOutro}) - vDescSubtot({vDescSubtot}) = {expected}"
                if passed
                else f"Total vNF incorreto. Esperado: {expected}, Encontrado: {vNF}"
            ),
            severity=Severity.ERROR if not passed else Severity.INFO,
            xpath="//total/ICMSTot/vNF",
            expected=str(expected),
            found=str(vNF) if not passed else None,
        )
    )

    return errors


@rule("TOTAL_002", Severity.ERROR)
def rule_total_002_item_vprod_calculation(element: etree._Element) -> list[RuleResult]:
    """TOTAL_002: Item vProd = qCom * vUnCom."""
    det_elements = element.xpath(".//nfe:det", namespaces=NS)
    errors = []

    if not det_elements:
        errors.append(
            RuleResult(
                rule_id="TOTAL_002",
                passed=False,
                message="Nenhum item (det) encontrado na NF-e",
                severity=Severity.ERROR,
                xpath="//det",
            )
        )
        return errors

    for i, det in enumerate(det_elements, 1):
        qCom = _find_decimal(det, ".//nfe:prod/nfe:qCom")
        vUnCom = _find_decimal(det, ".//nfe:prod/nfe:vUnCom")
        vProd = _find_decimal(det, ".//nfe:prod/nfe:vProd")

        if qCom is None or vUnCom is None or vProd is None:
            errors.append(
                RuleResult(
                    rule_id="TOTAL_002",
                    passed=False,
                    message=f"Item {i}: Campos necessários para cálculo do vProd ausentes (qCom, vUnCom, vProd)",
                    severity=Severity.ERROR,
                    xpath=f"//det[{i}]/prod",
                )
            )
            continue

        expected = _quantize(qCom * vUnCom)
        passed = _quantize(vProd) == expected

        errors.append(
            RuleResult(
                rule_id="TOTAL_002",
                passed=passed,
                message=(
                    f"Item {i}: vProd correto (qCom * vUnCom = {expected})"
                    if passed
                    else f"Item {i}: vProd incorreto. Esperado: {expected}, Encontrado: {vProd}"
                ),
                severity=Severity.ERROR if not passed else Severity.INFO,
                xpath=f"//det[{i}]/prod/vProd",
                expected=str(expected),
                found=str(vProd) if not passed else None,
            )
        )

    return errors
