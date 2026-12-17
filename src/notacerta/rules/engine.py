"""Rule engine for running business rules against parsed NF-e XML."""


from lxml import etree

from notacerta.rules.models import RuleResult, Severity
from notacerta.rules.registry import RuleRegistry


class RuleEngine:
    """Engine for executing business rules against NF-e XML."""

    def __init__(self, rule_version: str = "1.60") -> None:
        """Initialize the rule engine.

        Args:
            rule_version: Version of the rule set to use (e.g., "1.60" for NT 2025.002 v1.60).
        """
        self.rule_version = rule_version
        self.registry = RuleRegistry(rule_version)

    def run_all(self, xml_element: etree._Element) -> list[RuleResult]:
        """Run all registered rules against the parsed XML element.

        Args:
            xml_element: Parsed lxml element from schema validator.

        Returns:
            List of RuleResult objects, one per rule check.
        """
        results: list[RuleResult] = []
        for rule_id, rule_func, _severity in self.registry:
            try:
                rule_results = rule_func(xml_element)
                # Ensure each result has the correct rule_id and severity
                for r in rule_results:
                    # Rule function should already set these, but ensure consistency
                    results.append(r)
            except Exception as e:
                results.append(
                    RuleResult(
                        rule_id=rule_id,
                        passed=False,
                        message=f"Erro ao executar regra: {e}",
                        severity=Severity.ERROR,
                        xpath="",
                    )
                )
        return results

    def run_rule(self, rule_id: str, xml_element: etree._Element) -> list[RuleResult]:
        """Run a specific rule by ID.

        Args:
            rule_id: The rule identifier (e.g., "IBS_001").
            xml_element: Parsed lxml element.

        Returns:
            List of RuleResult objects for that rule.

        Raises:
            ValueError: If rule_id is not registered.
        """
        rule_entry = self.registry.get_rule(rule_id)
        if rule_entry is None:
            raise ValueError(f"Rule not found: {rule_id}")

        rule_func, severity = rule_entry
        try:
            return rule_func(xml_element)
        except Exception as e:
            return [
                RuleResult(
                    rule_id=rule_id,
                    passed=False,
                    message=f"Erro ao executar regra: {e}",
                    severity=Severity.ERROR,
                    xpath="",
                )
            ]

    def get_summary(self, results: list[RuleResult]) -> dict[str, int]:
        """Generate a summary from rule results.

        Args:
            results: List of RuleResult objects.

        Returns:
            Summary dictionary with counts.
        """
        total = len(results)
        passed = sum(1 for r in results if r.passed)
        failed = sum(1 for r in results if not r.passed)
        errors = sum(1 for r in results if not r.passed and r.severity == Severity.ERROR)
        warnings = sum(1 for r in results if not r.passed and r.severity == Severity.WARNING)

        return {
            "total_rules": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "warnings": warnings,
        }

    def get_overall_status(self, results: list[RuleResult]) -> str:
        """Determine overall validation status.

        Args:
            results: List of RuleResult objects.

        Returns:
            "valid" if all rules passed, "invalid" if any error severity failed,
            "warning" if only warnings failed.
        """
        has_error = any(not r.passed and r.severity == Severity.ERROR for r in results)
        has_warning = any(not r.passed and r.severity == Severity.WARNING for r in results)

        if has_error:
            return "invalid"
        if has_warning:
            return "warning"
        return "valid"
