from __future__ import annotations

from dataclasses import dataclass

from app.screening.types import RuleOutcome


@dataclass(frozen=True)
class TechnicalInputs:
    close_history: list[float]
    volume_history: list[int]


def _simple_moving_average(values: list[float], period: int) -> float:
    if len(values) < period:
        return sum(values) / len(values)
    subset = values[-period:]
    return sum(subset) / period


def _rolling_std(values: list[float], period: int) -> float:
    subset = values[-period:] if len(values) >= period else values
    if len(subset) <= 1:
        return 0.0
    mean = sum(subset) / len(subset)
    variance = sum((x - mean) ** 2 for x in subset) / len(subset)
    return variance**0.5


def _rsi(close: list[float], period: int = 14) -> float:
    if len(close) <= period:
        return 50.0
    deltas = [close[i] - close[i - 1] for i in range(1, len(close))]
    gains = [max(d, 0.0) for d in deltas[-period:]]
    losses = [abs(min(d, 0.0)) for d in deltas[-period:]]
    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def evaluate_technical_signals(inputs: TechnicalInputs) -> list[RuleOutcome]:
    if len(inputs.close_history) < 20:
        return [
            RuleOutcome(
                passed=False,
                reason_code="TECH_NOT_ENOUGH_DATA",
                message="Insufficient price history for technical confirmation",
                source="technical",
                score=0.0,
            )
        ]

    close = inputs.close_history
    volume = [float(v) for v in inputs.volume_history[-len(close) :]]
    current_close = float(close[-1])
    rsi = _rsi(close)

    ma20 = _simple_moving_average(close, 20)
    std20 = _rolling_std(close, 20)
    lower_band = ma20 - 2.0 * std20
    ma50 = _simple_moving_average(close, 50)
    ma200 = _simple_moving_average(close, 200)
    high_252 = max(close[-252:]) if len(close) >= 252 else max(close)
    distance_from_high = 1.0 - (current_close / high_252 if high_252 else 1.0)

    # Momentum exhaustion proxy: recent down move on declining volume.
    recent_change = (current_close / float(close[-6])) - 1 if len(close) >= 6 else 0.0
    volume_change = (float(volume[-1]) / float(volume[-6])) - 1 if len(volume) >= 6 else 0.0
    exhaustion = recent_change < 0 and volume_change < 0

    return [
        RuleOutcome(
            passed=30.0 <= rsi <= 45.0,
            reason_code="TECH_RSI_RECOVERY_ZONE",
            message=f"RSI14={rsi:.1f} (target 30-45 recovery zone)",
            source="technical",
            score=1.0 if 30.0 <= rsi <= 45.0 else 0.3,
        ),
        RuleOutcome(
            passed=current_close <= lower_band,
            reason_code="TECH_BB_LOWER_TOUCH",
            message=f"Close={current_close:.2f}, lower BB20={lower_band:.2f}",
            source="technical",
            score=1.0 if current_close <= lower_band else 0.2,
        ),
        RuleOutcome(
            passed=current_close >= ma50 and ma50 >= ma200,
            reason_code="TECH_TREND_CONTEXT",
            message=(
                f"Close={current_close:.2f}, MA50={ma50:.2f}, MA200={ma200:.2f}, "
                f"distance from 1Y high={distance_from_high:.1%}"
            ),
            source="technical",
            score=1.0 if current_close >= ma50 and ma50 >= ma200 else 0.4,
        ),
        RuleOutcome(
            passed=exhaustion,
            reason_code="TECH_SELLING_EXHAUSTION",
            message=(
                f"5D change={recent_change:.1%}, volume trend(5D)={volume_change:.1%}; "
                f"selling exhaustion={'yes' if exhaustion else 'no'}"
            ),
            source="technical",
            score=1.0 if exhaustion else 0.2,
        ),
    ]
