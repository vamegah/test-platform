import json
from pathlib import Path
from typing import Any

import yaml

_SAFE_SPEC_BASE = Path("/app").resolve()


def parse_api_spec(openapi_spec_path: str) -> dict[str, Any]:
    path = Path(openapi_spec_path).resolve()
    if not str(path).startswith(str(_SAFE_SPEC_BASE)):
        raise ValueError(f"Access denied: spec path outside permitted directory: {openapi_spec_path!r}")
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() in {".yaml", ".yml"}:
        return yaml.safe_load(raw)
    return json.loads(raw)


def extract_operation_summaries(openapi_spec_path: str) -> list[dict[str, str]]:
    spec = parse_api_spec(openapi_spec_path)
    operations: list[dict[str, str]] = []
    for route, methods in spec.get("paths", {}).items():
        for method, details in methods.items():
            operations.append(
                {
                    "method": method.upper(),
                    "path": route,
                    "summary": details.get("summary", "No summary provided"),
                }
            )
    return operations
