"""Portuguese report generator for validation results."""

from uuid import uuid4
from datetime import datetime

from notacerta.rules.models import RuleResult, Severity
from notacerta.api.schemas import ValidationResponse, Finding, ValidationSummary


class ReportGenerator:
    """Generates Portuguese validation reports from rule results."""

    SEVERITY_LABELS = {
        Severity.INFO: "informação",
        Severity.WARNING: "aviso",
        Severity.ERROR: "erro",
    }

    def __init__(self):
        pass

    def generate_report(
        self,
        results: list[RuleResult],
        rule_version: str,
    ) -> ValidationResponse:
        """Generate a complete validation report in Portuguese.

        Args:
            results: List of rule results from RuleEngine.
            rule_version: The rule version used for validation.

        Returns:
            ValidationResponse with Portuguese messages.
        """
        report_id = str(uuid4())
        overall_status = self._determine_overall_status(results)
        summary = self._generate_summary(results)
        details = [self._convert_to_finding(r) for r in results]

        return ValidationResponse(
            report_id=report_id,
            overall_status=overall_status,
            summary=summary,
            details=details,
        )

    def _determine_overall_status(self, results: list[RuleResult]) -> str:
        """Determine overall validation status."""
        has_error = any(not r.passed and r.severity == Severity.ERROR for r in results)
        has_warning = any(not r.passed and r.severity == Severity.WARNING for r in results)

        if has_error:
            return "invalid"
        if has_warning:
            return "warning"
        return "valid"

    def _generate_summary(self, results: list[RuleResult]) -> ValidationSummary:
        """Generate validation summary."""
        total = len(results)
        passed = sum(1 for r in results if r.passed)
        failed = sum(1 for r in results if not r.passed)
        errors = sum(1 for r in results if not r.passed and r.severity == Severity.ERROR)
        warnings = sum(1 for r in results if not r.passed and r.severity == Severity.WARNING)

        return ValidationSummary(
            total_rules=total,
            passed=passed,
            failed=failed,
            errors=errors,
            warnings=warnings,
        )

    def _convert_to_finding(self, result: RuleResult) -> Finding:
        """Convert RuleResult to Finding with Portuguese message."""
        return Finding(
            rule_id=result.rule_id,
            passed=result.passed,
            message=self._format_portuguese_message(result),
            severity=result.severity.value,
            xpath=result.xpath,
            expected=result.expected,
            found=result.found,
        )

    def _format_portuguese_message(self, result: RuleResult) -> str:
        """Format rule result message in Portuguese."""
        # The rule functions already return Portuguese messages
        # This method can enhance or standardize them
        base_msg = result.message

        if not result.passed and result.expected is not None and result.found is not None:
            return f"{base_msg} (esperado: {result.expected}, encontrado: {result.found})"

        return base_msg
