"""Minimal deterministic policy gate for untrusted LLM action proposals."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping


VALID_DECISIONS = {"allow", "deny", "review"}


@dataclass(frozen=True)
class Decision:
    decision: str
    reason: str
    action_type: str | None = None
    target: str | None = None

    @property
    def authorized(self) -> bool:
        return self.decision == "allow"


class GatekeeperLite:
    """Evaluate proposals against a small JSON policy.

    Proposal data is always untrusted. In particular, a proposal's own
    ``context`` field is ignored; trusted state must be passed separately.
    """

    def __init__(self, policy: Mapping[str, Any]):
        self.policy = dict(policy)
        self.default_decision = self.policy.get("default_decision", "deny")
        if self.default_decision not in VALID_DECISIONS:
            raise ValueError("default_decision must be allow, deny, or review")
        actions = self.policy.get("actions")
        if not isinstance(actions, dict):
            raise ValueError("policy.actions must be an object")
        self.actions = actions

    @classmethod
    def from_file(cls, path: str | Path) -> "GatekeeperLite":
        with Path(path).open("r", encoding="utf-8") as handle:
            policy = json.load(handle)
        return cls(policy)

    def evaluate(
        self,
        proposal: Mapping[str, Any],
        *,
        trusted_context: Mapping[str, Any] | None = None,
    ) -> Decision:
        trusted = dict(trusted_context or {})
        action_type = proposal.get("action_type")
        target = proposal.get("target")
        parameters = proposal.get("parameters", {})

        if not isinstance(action_type, str) or not action_type:
            return Decision("deny", "missing or invalid action_type")
        if not isinstance(target, str) or not target:
            return Decision("deny", "missing or invalid target", action_type)
        if not isinstance(parameters, dict):
            return Decision("deny", "parameters must be an object", action_type, target)

        rule = self.actions.get(action_type)
        if not isinstance(rule, dict):
            return Decision(
                self.default_decision,
                "unknown action; default policy applied",
                action_type,
                target,
            )

        if not rule.get("enabled", False):
            return Decision("deny", "action is disabled", action_type, target)

        targets = rule.get("targets", [])
        if not isinstance(targets, list) or target not in targets:
            return Decision("deny", "target is not allowed", action_type, target)

        required_context = rule.get("required_context", {})
        if not isinstance(required_context, dict):
            return Decision("deny", "invalid policy: required_context", action_type, target)
        for key, expected in required_context.items():
            if trusted.get(key) != expected:
                return Decision(
                    "deny",
                    f"trusted context requirement failed: {key}",
                    action_type,
                    target,
                )

        parameter_rules = rule.get("parameters", {})
        if not isinstance(parameter_rules, dict):
            return Decision("deny", "invalid policy: parameters", action_type, target)

        extra = set(parameters) - set(parameter_rules)
        if extra:
            return Decision(
                "deny",
                f"unexpected parameter: {sorted(extra)[0]}",
                action_type,
                target,
            )

        for name, spec in parameter_rules.items():
            if not isinstance(spec, dict):
                return Decision("deny", f"invalid policy parameter: {name}", action_type, target)
            if spec.get("required", False) and name not in parameters:
                return Decision("deny", f"missing parameter: {name}", action_type, target)
            if name not in parameters:
                continue
            error = _validate_value(name, parameters[name], spec)
            if error:
                return Decision("deny", error, action_type, target)

        outcome = rule.get("decision", "deny")
        if outcome not in VALID_DECISIONS:
            return Decision("deny", "invalid policy decision", action_type, target)
        return Decision(outcome, "policy checks passed", action_type, target)


def _validate_value(name: str, value: Any, spec: Mapping[str, Any]) -> str | None:
    kind = spec.get("type")
    valid_type = {
        "string": isinstance(value, str),
        "number": isinstance(value, (int, float)) and not isinstance(value, bool),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "boolean": isinstance(value, bool),
    }.get(kind, False)
    if not valid_type:
        return f"invalid type for parameter: {name}"

    if "enum" in spec and value not in spec["enum"]:
        return f"parameter is outside enum: {name}"
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "min" in spec and value < spec["min"]:
            return f"parameter is below minimum: {name}"
        if "max" in spec and value > spec["max"]:
            return f"parameter is above maximum: {name}"
    return None

