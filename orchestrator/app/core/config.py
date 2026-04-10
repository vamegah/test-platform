import os
import sys
from pathlib import Path

from pydantic_settings import BaseSettings

# Allow importing the shared config loader from the repo root
_REPO_ROOT = Path(__file__).resolve().parents[4]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))


class Settings(BaseSettings):
    redis_host: str = "localhost"
    redis_port: int = 6379
    rabbitmq_host: str = "localhost"
    test_timeout_seconds: int = 300
    target_base_url: str = "http://localhost:8080"
    test_root: str = "/app/automation_framework/tests"
    test_reports_dir: str = "/app/reports"

    class Config:
        env_file = ".env"


def _apply_env_yaml_overrides(s: Settings) -> Settings:
    """If TEST_ENV is sit/uat/prod, overlay YAML values that were not
    explicitly set via environment variables."""
    env_name = os.getenv("TEST_ENV", "").lower()
    if env_name not in {"sit", "uat", "prod"}:
        return s
    try:
        from config.env_config import load_env_config
        cfg = load_env_config(env_name)
    except Exception:
        return s

    if not os.getenv("REDIS_HOST"):
        s.redis_host = cfg.redis_host
    if not os.getenv("REDIS_PORT"):
        s.redis_port = cfg.redis_port
    if not os.getenv("RABBITMQ_HOST"):
        s.rabbitmq_host = cfg.rabbitmq_host
    if not os.getenv("TARGET_BASE_URL"):
        s.target_base_url = cfg.base_url
    if not os.getenv("TEST_TIMEOUT_SECONDS"):
        s.test_timeout_seconds = cfg.test_timeout_seconds
    return s


settings = _apply_env_yaml_overrides(Settings())
