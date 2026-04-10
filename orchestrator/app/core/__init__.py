"""Core orchestration services and configuration."""

from app.core.config import settings
from app.core.test_executor import TestExecutor

__all__ = ["settings", "TestExecutor"]
