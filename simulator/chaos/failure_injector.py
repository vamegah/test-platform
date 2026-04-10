from contextlib import contextmanager
import random
import time


class ChaosInjectionError(RuntimeError):
    """Raised when chaos fault injection triggers a simulated failure."""


@contextmanager
def inject_latency(seconds=2):
    if seconds < 0:
        raise ValueError("seconds must be non-negative")
    start = time.time()
    yield
    elapsed = time.time() - start
    if elapsed < seconds:
        time.sleep(seconds - elapsed)


@contextmanager
def inject_error_rate(rate=0.5):
    if not 0 <= rate <= 1:
        raise ValueError("rate must be between 0 and 1")
    if random.random() < rate:
        raise ChaosInjectionError("Injected chaos failure")
    yield


@contextmanager
def inject_jitter(min_seconds=0.1, max_seconds=0.5):
    if min_seconds < 0 or max_seconds < 0:
        raise ValueError("jitter bounds must be non-negative")
    if min_seconds > max_seconds:
        raise ValueError("min_seconds cannot be greater than max_seconds")
    time.sleep(random.uniform(min_seconds, max_seconds))
    yield
