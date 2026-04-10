import glob
import os
import time
from dataclasses import dataclass

import defusedxml.ElementTree as ET
from prometheus_client import Counter, Gauge, Histogram, start_http_server

test_run_counter = Counter("test_runs_total", "Total test runs", ["suite", "result"])
test_duration = Histogram("test_duration_seconds", "Test duration", ["suite"])
flaky_percentage = Gauge("flaky_test_percentage", "Percent of flaky tests detected")
last_report_timestamp = Gauge("latest_report_timestamp", "Unix timestamp of most recently processed junit report")
tests_per_suite = Gauge("tests_per_suite", "Number of tests discovered in the latest report", ["suite"])
failures_per_suite = Gauge("failures_per_suite", "Number of failed tests in the latest report", ["suite"])
skipped_per_suite = Gauge("skipped_per_suite", "Number of skipped tests in the latest report", ["suite"])


@dataclass
class ReportSummary:
    suite_name: str
    tests: int
    failures: int
    skipped: int
    duration: float


def record_metrics(suite, result, duration):
    test_run_counter.labels(suite=suite, result=result).inc()
    test_duration.labels(suite=suite).observe(duration)


def summarize_report(report_path):
    tree = ET.parse(report_path)
    root = tree.getroot()

    if root.tag == "testsuite":
        suites = [root]
    else:
        suites = list(root.findall("testsuite"))

    summaries: list[ReportSummary] = []
    for suite in suites:
        summaries.append(
            ReportSummary(
                suite_name=suite.attrib.get("name", "automation"),
                tests=int(suite.attrib.get("tests", 0)),
                failures=int(suite.attrib.get("failures", 0)),
                skipped=int(suite.attrib.get("skipped", 0)),
                duration=float(suite.attrib.get("time", 0.0)),
            )
        )
    return summaries


def process_report(report_path):
    summaries = summarize_report(report_path)
    flaky_suites = 0

    for summary in summaries:
        flaky = summary.failures > 0 and summary.skipped > 0
        if flaky:
            flaky_suites += 1

        if summary.failures == 0:
            result = "passed"
        elif summary.failures < summary.tests:
            result = "partial"
        else:
            result = "failed"

        record_metrics(summary.suite_name, result, summary.duration)
        tests_per_suite.labels(suite=summary.suite_name).set(summary.tests)
        failures_per_suite.labels(suite=summary.suite_name).set(summary.failures)
        skipped_per_suite.labels(suite=summary.suite_name).set(summary.skipped)

    flaky_percentage.set((flaky_suites / max(len(summaries), 1)) * 100)
    last_report_timestamp.set(int(time.time()))


if __name__ == "__main__":
    start_http_server(8001)
    seen_reports: set[str] = set()
    report_glob = os.getenv("METRICS_REPORT_GLOB", "/app/reports/*.xml")
    while True:
        for report in glob.glob(report_glob):
            if report in seen_reports:
                continue
            process_report(report)
            seen_reports.add(report)
        time.sleep(5)
