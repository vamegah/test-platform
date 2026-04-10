from fastapi import FastAPI, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from app.api import endpoints

app = FastAPI(title="Enterprise Test Orchestrator", version="1.0.0")
app.include_router(endpoints.router, prefix="/api/v1")


@app.get("/health")
def health():
    return {"status": "alive"}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
