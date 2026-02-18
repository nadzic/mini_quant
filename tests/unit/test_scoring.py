from app.scoring.composite import rank_candidates, score_candidate
from app.screening.types import RuleOutcome


def test_composite_scoring_and_ranking() -> None:
    outcomes_a = [
        RuleOutcome(True, "VALUE_MARGIN_OF_SAFETY", "ok", "fundamental", 1.0),
        RuleOutcome(True, "RISK_DEBT_CONTROL", "ok", "fundamental", 1.0),
        RuleOutcome(True, "TECH_TREND_CONTEXT", "ok", "technical", 0.8),
        RuleOutcome(True, "VOL_IV_RELATIVE_HISTORY", "ok", "options", 0.9),
    ]
    outcomes_b = [
        RuleOutcome(False, "VALUE_MARGIN_OF_SAFETY", "bad", "fundamental", 0.2),
        RuleOutcome(False, "RISK_DEBT_CONTROL", "bad", "fundamental", 0.3),
        RuleOutcome(False, "TECH_TREND_CONTEXT", "bad", "technical", 0.2),
        RuleOutcome(False, "VOL_IV_RELATIVE_HISTORY", "bad", "options", 0.2),
    ]
    s1 = score_candidate("AAA", outcomes_a)
    s2 = score_candidate("BBB", outcomes_b)
    ranked = rank_candidates([s2, s1], top_n=2)
    assert ranked[0].symbol == "AAA"
    assert ranked[0].composite_score > ranked[1].composite_score
