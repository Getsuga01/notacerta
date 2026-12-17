"""Rule registry for discovering and managing business rules."""

import importlib
import inspect
from collections.abc import Iterator

from notacerta.rules.models import RuleFunction, Severity


class RuleRegistry:
    """Registry for discovering and managing versioned business rules."""

    def __init__(self, version: str = "1.60") -> None:
        self.version = version
        self._rules: dict[str, tuple[RuleFunction, Severity]] = {}
        self._discover_rules()

    def _discover_rules(self) -> None:
        """Discover all @rule decorated functions in the rules modules."""
        # Import all rule modules to trigger decorator registration
        from notacerta.rules import cnpj, ibs_cbs, totals  # noqa: F401

        # Scan all imported modules for rule functions
        for module_name in [
            "notacerta.rules.ibs_cbs",
            "notacerta.rules.totals",
            "notacerta.rules.cnpj",
        ]:
            module = importlib.import_module(module_name)
            for _name, obj in inspect.getmembers(module):
                if inspect.isfunction(obj) and hasattr(obj, "_rule_id"):
                    rule_id = obj._rule_id
                    severity = getattr(obj, "_rule_severity", Severity.ERROR)
                    if rule_id in self._rules:
                        raise ValueError(f"Duplicate rule_id: {rule_id}")
                    self._rules[rule_id] = (obj, severity)

    def get_rule(self, rule_id: str) -> tuple[RuleFunction, Severity] | None:
        """Get a rule function by ID."""
        return self._rules.get(rule_id)

    def get_all_rules(self) -> dict[str, tuple[RuleFunction, Severity]]:
        """Get all registered rules."""
        return self._rules.copy()

    def get_rule_ids(self) -> list[str]:
        """Get list of all rule IDs."""
        return sorted(self._rules.keys())

    def __len__(self) -> int:
        return len(self._rules)

    def __contains__(self, rule_id: str) -> bool:
        return rule_id in self._rules

    def __iter__(self) -> Iterator[tuple[str, RuleFunction, Severity]]:
        for rule_id, (func, severity) in self._rules.items():
            yield rule_id, func, severity
