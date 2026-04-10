import os
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

import redis
from prometheus_client import Counter, Histogram

from app.core.config import settings

RUN_COUNTER = Counter("orchestrator_test_runs_total", "Total orchestrated test runs", ["suite", "status"])
RUN_DURATION = Histogram("orchestrator_test_duration_seconds", "Execution time for orchestrated test runs", ["suite"])


class TestExecutor:
    SUITE_PATHS = {
        "api": "api",
        "ui": "ui",
        "performance": "performance",
        "security": "security",
        "resilience": "resilience",
        "event_driven": "event_driven",
        "db": "db",
        "accessibility": "accessibility",
        "all": "",
    }

    def __init__(self):
        self.redis_client = redis.Redis(
            host=settings.redis_host, port=settings.redis_port, decode_responses=True
        )

    @staticmethod
    def _safe_suite_path(suite_subdir: str, base: str) -> str:
        resolved_base = Path(base).resolve()
        candidate = (resolved_base / suite_subdir).resolve() if suite_subdir else resolved_base
        if not str(candidate).startswith(str(resolved_base)):
            raise ValueError(f"Path traversal detected for suite subdir: {suite_subdir!r}")
        return str(candidate)

    @staticmethod
    def _safe_report_path(reports_dir: str, run_id: str) -> str:
        resolved_base = Path(reports_dir).resolve()
        candidate = (resolved_base / f"{run_id}.xml").resolve()
        if not str(candidate).startswith(str(resolved_base)):
            raise ValueError(f"Path traversal detected for run_id: {run_id!r}")
        return str(candidate)

    def start_run(self, request):
        run_id = str(uuid.uuid4())
        self.redis_client.hset(
            f"run:{run_id}",
            mapping={
                "status": "started",
                "suite": request.suite,
                "env": request.environment,
                "parallel": str(request.parallel).lower(),
                "start_time": datetime.now(timezone.utc).isoformat(),
            },
        )
        return run_id

    def execute(self, run_id):
        run_data = self.redis_client.hgetall(f"run:{run_id}")
        suite = run_data["suite"]
        if suite not in self.SUITE_PATHS:
            raise ValueError(f"Unknown suite: {suite!r}")
        env = run_data["env"]
        suite_subdir = self.SUITE_PATHS[suite]
        target_path = self._safe_suite_path(suite_subdir, settings.test_root)
        report_path = self._safe_report_path(settings.test_reports_dir, run_id)
        os.makedirs(settings.test_reports_dir, exist_ok=True)
        cmd = [
            "pytest",
            target_path,
            f"--env={env}",
            f"--sut-base-url={settings.target_base_url}",
            f"--rabbitmq-host={settings.rabbitmq_host}",
            f"--junitxml={report_path}",
        ]
        if run_data.get("parallel") == "true":
            cmd += ["-n", "auto"]
        start_time = datetime.now(timezone.utc)
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=settings.test_timeout_seconds,
                cwd="/app",
            )
            status = "passed" if result.returncode == 0 else "failed"
        except subprocess.TimeoutExpired:
            status = "timeout"
            result = None
        duration = (datetime.now(timezone.utc) - start_time).total_seconds()
        self.redis_client.hset(f"run:{run_id}", "status", status)
        self.redis_client.hset(f"run:{run_id}", "end_time", datetime.now(timezone.utc).isoformat())
        self.redis_client.hset(f"run:{run_id}", "report_path", report_path)
        self.redis_client.hset(f"run:{run_id}", "duration_seconds", duration)
        RUN_COUNTER.labels(suite=suite, status=status).inc()
        RUN_DURATION.labels(suite=suite).observe(duration)
        if result:
            self.redis_client.hset(f"run:{run_id}", "stdout", result.stdout[-1000:])
            self.redis_client.hset(f"run:{run_id}", "stderr", result.stderr[-1000:])

    def get_status(self, run_id):
        return self.redis_client.hgetall(f"run:{run_id}")
