import logging
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from ai_module.flaky_detector.flaky_classifier import FlakySignal, classify_flakiness

logger = logging.getLogger(__name__)


@dataclass
class FlakyTestObservation:
    test_name: str
    statuses: list[str]


_SAFE_REPORTS_BASE = Path("/app/reports").resolve()


def _safe_report_path(junit_xml_path: str) -> Path:
    path = Path(junit_xml_path).resolve()
    if not str(path).startswith(str(_SAFE_REPORTS_BASE)):
        raise ValueError(f"Access denied: report path outside permitted directory: {junit_xml_path!r}")
    return path


def summarize_test_outcomes(junit_xml_path: str) -> dict[str, list[str]]:
    path = _safe_report_path(junit_xml_path)
    if not path.exists():
        raise FileNotFoundError(f"JUnit report not found: {junit_xml_path}")

    df = pd.read_xml(path)
    if "name" not in df:
        return {}

    outcomes: dict[str, list[str]] = defaultdict(list)
    for _, row in df.iterrows():
        status = "failed" if pd.notna(row.get("failure")) else "passed"
        if pd.notna(row.get("skipped")):
            status = "skipped"
        outcomes[row["name"]].append(status)
    return dict(outcomes)


def detect_flaky_tests(junit_xml_path: str) -> list:
    """Single-run detection: any test with mixed statuses in one report."""
    try:
        outcomes = summarize_test_outcomes(junit_xml_path)
        return sorted(
            test_name
            for test_name, statuses in outcomes.items()
            if len(set(statuses)) > 1
        )
    except (FileNotFoundError, ValueError, KeyError) as exc:
        logger.warning("Could not analyze JUnit report %r: %s", junit_xml_path, exc)
        return []


def detect_flaky_tests_across_runs(junit_xml_paths: list[str]) -> list[dict]:
    """Multi-run detection: aggregates outcomes across multiple JUnit reports
    and uses FlakySignal / classify_flakiness to score each test."""
    aggregated: dict[str, list[str]] = defaultdict(list)
    for path in junit_xml_paths:
        try:
            outcomes = summarize_test_outcomes(path)
        except (FileNotFoundError, ValueError, KeyError) as exc:
            logger.warning("Skipping unreadable report %r: %s", path, exc)
            continue
        for test_name, statuses in outcomes.items():
            aggregated[test_name].extend(statuses)

    results = []
    for test_name, statuses in aggregated.items():
        non_skipped = [s for s in statuses if s != "skipped"]
        if not non_skipped:
            continue
        pass_rate = non_skipped.count("passed") / len(non_skipped)
        retry_count = len(non_skipped) - 1
        signal = FlakySignal(
            test_name=test_name,
            retry_count=retry_count,
            pass_rate=pass_rate,
        )
        classification = classify_flakiness(signal)
        results.append(
            {
                "test_name": test_name,
                "runs": len(non_skipped),
                "pass_rate": round(pass_rate, 3),
                "classification": classification,
            }
        )

    return sorted(results, key=lambda r: r["pass_rate"])
