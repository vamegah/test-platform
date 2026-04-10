import re
from collections import Counter
from pathlib import Path

_SAFE_LOG_BASE = Path("/app/logs").resolve()


def analyze_logs(log_file_path: str) -> dict:
    path = Path(log_file_path).resolve()
    if not str(path).startswith(str(_SAFE_LOG_BASE)):
        raise ValueError(f"Access denied: log path outside permitted directory: {log_file_path!r}")
    if not path.exists():
        raise FileNotFoundError(f"Log file not found: {log_file_path}")

    logs = path.read_text(encoding="utf-8", errors="replace")
    errors: list[str] = re.findall(r"ERROR.*", logs)
    flaky_patterns: list[str] = re.findall(r"flaky|retry", logs, re.IGNORECASE)
    root_causes: Counter[str] = Counter()
    matched_endpoints: list[str] = re.findall(r"/[A-Za-z0-9_\-/]+", logs)
    endpoints: Counter[str] = Counter(matched_endpoints)
    has_timeout: bool = bool(re.search(r"timeout", logs, re.IGNORECASE))
    has_messaging: bool = bool(re.search(r"rabbitmq|queue", logs, re.IGNORECASE))
    has_contract: bool = bool(re.search(r"schema|contract", logs, re.IGNORECASE))
    if has_timeout:
        root_causes["timeout"] += 1
    if has_messaging:
        root_causes["messaging"] += 1
    if has_contract:
        root_causes["contract"] += 1
    return {
        "error_count": len(errors),
        "flaky_hints": len(flaky_patterns),
        "root_causes": dict(root_causes),
        "top_endpoints": endpoints.most_common(5),
        "sample_errors": errors[:5],
    }
