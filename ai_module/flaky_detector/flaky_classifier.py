from dataclasses import dataclass


@dataclass
class FlakySignal:
    test_name: str
    retry_count: int
    pass_rate: float


def flakiness_score(signal: FlakySignal) -> float:
    normalized_retry = min(signal.retry_count / 5, 1.0)
    instability = 1.0 - signal.pass_rate
    return round((normalized_retry * 0.4) + (instability * 0.6), 3)


def classify_flakiness(signal: FlakySignal) -> str:
    if not 0 <= signal.pass_rate <= 1:
        raise ValueError("pass_rate must be between 0 and 1")
    if signal.retry_count < 0:
        raise ValueError("retry_count must be zero or greater")

    score = flakiness_score(signal)
    if signal.pass_rate < 0.5:
        return "stable-failure"
    if score >= 0.35:
        return "likely-flaky"
    return "stable"
