from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RuleOutcome:
    passed: bool
    reason_code: str
    message: str
    source: str
    score: float
