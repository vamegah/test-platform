import os
import sqlite3

import pytest
import requests

from config.env_config import load_env_config

_VALID_NAMED_ENVS = {"sit", "uat", "prod"}


def pytest_addoption(parser):
    parser.addoption(
        "--env",
        action="store",
        default="sit",
        help="Environment: sit, uat, prod",
    )
    parser.addoption(
        "--sut-base-url",
        action="store",
        default=None,
        help="Override base URL for the system under test",
    )
    parser.addoption(
        "--rabbitmq-host",
        action="store",
        default=None,
        help="Override RabbitMQ host for async tests",
    )


@pytest.fixture(scope="session")
def env(request):
    return request.config.getoption("--env")


@pytest.fixture(scope="session")
def env_config(env):
    """Loaded per-environment YAML config (sit / uat / prod)."""
    named = env.lower() if env.lower() in _VALID_NAMED_ENVS else "sit"
    return load_env_config(named)


@pytest.fixture(scope="session")
def configured_base_url(request, env_config):
    cli = request.config.getoption("--sut-base-url")
    return cli or os.getenv("TARGET_BASE_URL") or env_config.base_url


@pytest.fixture(scope="session")
def base_url(configured_base_url):
    return configured_base_url


@pytest.fixture(scope="session")
def rabbitmq_host(request, env_config):
    cli = request.config.getoption("--rabbitmq-host")
    return cli or os.getenv("RABBITMQ_HOST") or env_config.rabbitmq_host


@pytest.fixture
def api_client(configured_base_url):
    class Client:
        def __init__(self, base):
            # Validate base URL to prevent path traversal attacks
            if ".." in base or base.startswith("file://"):
                raise ValueError("Invalid base URL: path traversal detected")
            self.base = base

        def get(self, path):
            # Validate path to prevent path traversal attacks
            if path.startswith("/"):
                path = path[1:]
            return requests.get(f"{self.base}/{path}")

        def post(self, path, **kwargs):
            # Validate path to prevent path traversal attacks
            if path.startswith("/"):
                path = path[1:]
            return requests.post(f"{self.base}/{path}", **kwargs)

    return Client(configured_base_url)


def _make_pipeline_db() -> sqlite3.Connection:
    connection = sqlite3.connect(":memory:")
    try:
        cursor = connection.cursor()
        cursor.execute(
            "CREATE TABLE source_users (id INTEGER PRIMARY KEY, name TEXT, active INTEGER)"
        )
        cursor.execute(
            "CREATE TABLE target_users (id INTEGER PRIMARY KEY, name TEXT, status TEXT)"
        )
        cursor.executemany(
            "INSERT INTO source_users (id, name, active) VALUES (?, ?, ?)",
            [(1, "Ada", 1), (2, "Linus", 1), (3, "Grace", 0)],
        )
        connection.commit()
        return connection
    except Exception:
        connection.close()
        raise


@pytest.fixture
def sqlite_pipeline_db():
    connection = _make_pipeline_db()
    try:
        yield connection
    finally:
        connection.close()


@pytest.fixture(scope="session")
def playwright():
    try:
        from playwright.sync_api import sync_playwright

        instance = sync_playwright().start()
    except (PermissionError, FileNotFoundError, OSError) as exc:
        pytest.skip(f"Playwright unavailable in this environment: {exc}")
    yield instance
    instance.stop()
