from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

_CONFIG_DIR = Path(__file__).parent

_VALID_ENVS = {"sit", "uat", "prod"}


@dataclass
class EnvConfig:
    environment: str
    base_url: str
    rabbitmq_host: str
    redis_host: str
    redis_port: int
    test_timeout_seconds: int


def load_env_config(env: str) -> EnvConfig:
    env = env.lower()
    if env not in _VALID_ENVS:
        raise ValueError(f"Unknown environment '{env}'. Valid options: {sorted(_VALID_ENVS)}")
    config_path = _CONFIG_DIR / f"{env}.yml"
    with config_path.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return EnvConfig(
        environment=data["environment"],
        base_url=data["base_url"],
        rabbitmq_host=data["rabbitmq_host"],
        redis_host=data["redis_host"],
        redis_port=int(data["redis_port"]),
        test_timeout_seconds=int(data["test_timeout_seconds"]),
    )
