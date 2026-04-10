import os

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from fastapi.security import APIKeyHeader

from app.core.test_executor import TestExecutor
from app.models.test_suite import TestRunRequest, TestRunResponse

router = APIRouter()
executor = TestExecutor()

_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def _verify_api_key(key: str | None = Depends(_api_key_header)) -> None:
    expected = os.getenv("ORCHESTRATOR_API_KEY")
    if expected and key != expected:
        raise HTTPException(status_code=403, detail="Invalid or missing API key")


@router.post("/run", response_model=TestRunResponse, dependencies=[Depends(_verify_api_key)])
async def run_tests(request: TestRunRequest, background_tasks: BackgroundTasks):
    run_id = executor.start_run(request)
    background_tasks.add_task(executor.execute, run_id)
    return TestRunResponse(run_id=run_id, status="started")


@router.get("/status/{run_id}", dependencies=[Depends(_verify_api_key)])
def get_status(run_id: str):
    data = executor.get_status(run_id)
    if not data:
        raise HTTPException(status_code=404, detail="Run not found")
    return data


@router.get("/runs", dependencies=[Depends(_verify_api_key)])
def list_runs(limit: int = 20):
    """Return the most recent run IDs and their statuses."""
    keys = executor.redis_client.keys("run:*")
    runs = []
    for key in keys[:limit]:
        run_id = key.split(":", 1)[1]
        data = executor.redis_client.hgetall(key)
        runs.append({
            "run_id": run_id,
            "status": data.get("status"),
            "suite": data.get("suite"),
            "env": data.get("env"),
            "start_time": data.get("start_time"),
            "duration_seconds": data.get("duration_seconds"),
        })
    runs.sort(key=lambda r: r["start_time"] or "", reverse=True)
    return runs
