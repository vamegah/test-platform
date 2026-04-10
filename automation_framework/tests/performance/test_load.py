import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pytest
import requests

_CONCURRENCY = 10
_REQUESTS_PER_WORKER = 5
_TOTAL_REQUESTS = _CONCURRENCY * _REQUESTS_PER_WORKER
_MAX_AVG_LATENCY_S = 0.5
_MIN_THROUGHPUT_RPS = 20


def _single_request(base_url: str) -> float:
    start = time.perf_counter()
    response = requests.get(f"{base_url}/users", timeout=3)
    assert response.status_code == 200
    return time.perf_counter() - start


@pytest.mark.performance
def test_response_time_under_load(configured_base_url):
    times = []
    for _ in range(30):
        start = time.perf_counter()
        response = requests.get(f"{configured_base_url}/users", timeout=3)
        assert response.status_code == 200
        times.append(time.perf_counter() - start)
    avg = sum(times) / len(times)
    assert avg < _MAX_AVG_LATENCY_S, f"Avg latency {avg:.3f}s exceeded {_MAX_AVG_LATENCY_S}s threshold"


@pytest.mark.performance
def test_throughput_under_concurrent_load(configured_base_url):
    """Fires _TOTAL_REQUESTS concurrently and asserts minimum RPS throughput."""
    wall_start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=_CONCURRENCY) as pool:
        futures = [
            pool.submit(_single_request, configured_base_url)
            for _ in range(_TOTAL_REQUESTS)
        ]
        latencies = [f.result() for f in as_completed(futures)]
    wall_elapsed = time.perf_counter() - wall_start

    throughput_rps = _TOTAL_REQUESTS / wall_elapsed
    avg_latency = sum(latencies) / len(latencies)
    p95_latency = sorted(latencies)[int(len(latencies) * 0.95)]

    assert throughput_rps >= _MIN_THROUGHPUT_RPS, (
        f"Throughput {throughput_rps:.1f} RPS below minimum {_MIN_THROUGHPUT_RPS} RPS"
    )
    assert avg_latency < _MAX_AVG_LATENCY_S, (
        f"Avg latency {avg_latency:.3f}s exceeded {_MAX_AVG_LATENCY_S}s under concurrent load"
    )
    assert p95_latency < 1.0, f"P95 latency {p95_latency:.3f}s exceeded 1.0s SLA"
