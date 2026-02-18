from app.screening.technical_signals import TechnicalInputs, evaluate_technical_signals


def test_technical_signals_returns_not_enough_data_outcome() -> None:
    inputs = TechnicalInputs(close_history=[100.0, 101.0, 102.0], volume_history=[1000, 1100, 1200])

    outcomes = evaluate_technical_signals(inputs)

    assert len(outcomes) == 1
    assert outcomes[0].reason_code == "TECH_NOT_ENOUGH_DATA"
    assert outcomes[0].passed is False
    assert outcomes[0].score == 0.0


def test_technical_signals_returns_expected_codes_with_sufficient_history() -> None:
    close_history = [100.0 + i for i in range(30)]
    volume_history = [1_000_000 + i * 1000 for i in range(30)]
    inputs = TechnicalInputs(close_history=close_history, volume_history=volume_history)

    outcomes = evaluate_technical_signals(inputs)
    reason_codes = {o.reason_code for o in outcomes}

    assert len(outcomes) == 4
    assert reason_codes == {
        "TECH_RSI_RECOVERY_ZONE",
        "TECH_BB_LOWER_TOUCH",
        "TECH_TREND_CONTEXT",
        "TECH_SELLING_EXHAUSTION",
    }
