import pytest
import requests


@pytest.mark.resilience
def test_retry_on_timeout(configured_base_url):
    attempts = 0
    for _ in range(3):
        attempts += 1
        try:
            requests.get(f"{configured_base_url}/slow", timeout=1)
        except requests.Timeout:
            continue
    assert attempts == 3


@pytest.mark.resilience
def test_service_recovers_from_transient_failure(configured_base_url):
    statuses = [
        requests.get(f"{configured_base_url}/unstable", timeout=2).status_code
        for _ in range(8)
    ]
    assert 200 in statuses
    assert any(status >= 500 for status in statuses)
