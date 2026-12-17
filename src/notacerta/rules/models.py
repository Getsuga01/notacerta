"""Rule models for NT 2025.002 business rules."""

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

from lxml import etree


class Severity(StrEnum):
    """Severity levels for rule results."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


@dataclass(frozen=True)
class RuleResult:
    """Result of a single rule validation."""

    rule_id: str
    passed: bool
    message: str
    severity: Severity
    xpath: str
    expected: str | None = None
    found: str | None = None


# Type alias for rule functions - using Callable with proper signature
RuleFunction = Callable[[etree._Element], list[RuleResult]]


def rule(rule_id: str, severity: Severity = Severity.ERROR) -> Callable[[RuleFunction], RuleFunction]:
    """Decorator to register a rule function.

    Args:
        rule_id: Unique identifier for the rule (e.g., "IBS_001").
        severity: Severity level if the rule fails.
    """

    def decorator(func: RuleFunction) -> RuleFunction:
        func._rule_id = rule_id  # type: ignore[attr-defined]
        func._rule_severity = severity  # type: ignore[attr-defined]
        return func

    return decorator
