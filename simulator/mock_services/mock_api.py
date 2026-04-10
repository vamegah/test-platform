import os
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import time
import random
from typing import Dict

app = FastAPI()
ORDERS: Dict[str, dict] = {}

_MOCK_USERNAME = os.getenv("MOCK_ADMIN_USERNAME") or "grid_admin"
_MOCK_PASSWORD = os.getenv("MOCK_ADMIN_PASSWORD") or "grid_secret"
_MOCK_TOKEN = os.getenv("MOCK_VALID_TOKEN") or "grid-valid-token"
VALID_TOKENS = {_MOCK_TOKEN: _MOCK_USERNAME}


class OrderRequest(BaseModel):
    request_id: str
    amount: float


class LoginRequest(BaseModel):
    username: str
    password: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/slow")
def slow():
    time.sleep(random.uniform(3, 6))
    return {"status": "delayed"}


@app.get("/unstable")
def unstable():
    if random.random() < 0.3:
        raise HTTPException(status_code=503, detail="temporary service disruption")
    return {"status": "ok"}


@app.get("/users")
def users():
    return [
        {"id": 1, "name": "Grid Operator", "role": "dispatcher"},
        {"id": 2, "name": "Market Analyst", "role": "analyst"},
        {"id": 3, "name": "Reliability Engineer", "role": "sdet"},
    ]


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="utf-8" />
        <title>Grid Validation Dashboard</title>
    </head>
    <body>
        <nav aria-label="Primary">
            <a href="#main">Skip to content</a>
        </nav>
        <main id="main">
            <h1>Validation Control Center</h1>
            <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='80'%3E%3Crect width='160' height='80' fill='%230d3b66'/%3E%3Ctext x='14' y='45' fill='white' font-size='16'%3EGrid Status%3C/text%3E%3C/svg%3E" alt="Transmission network overview" />
            <label for="environment">Environment</label>
            <select id="environment" name="environment">
                <option>SIT</option>
                <option>UAT</option>
            </select>
            <button type="button">Run Regression Suite</button>
        </main>
    </body>
    </html>
    """


@app.post("/orders", status_code=201)
def create_order(order: OrderRequest):
    ORDERS[order.request_id] = {
        "request_id": order.request_id,
        "amount": order.amount,
        "status": "accepted",
        "processed": True,
    }
    return ORDERS[order.request_id]


@app.get("/orders/{request_id}")
def get_order(request_id: str):
    if request_id not in ORDERS:
        raise HTTPException(status_code=404, detail="Order not found")
    return ORDERS[request_id]


@app.post("/auth/login")
def login(payload: LoginRequest):
    if any(marker in payload.username for marker in ["'", "--", ";", " OR "]):
        raise HTTPException(status_code=400, detail="Suspicious input detected")
    if payload.username == _MOCK_USERNAME and payload.password == _MOCK_PASSWORD:
        return {"access_token": _MOCK_TOKEN, "token_type": "bearer"}
    raise HTTPException(status_code=401, detail="Invalid credentials")


@app.get("/auth/protected")
def protected_resource(token: str | None = Query(default=None)):
    if token is None:
        raise HTTPException(status_code=401, detail="Missing bearer token")
    if token not in VALID_TOKENS:
        raise HTTPException(status_code=403, detail="Invalid token")
    return {"status": "authorized", "user": VALID_TOKENS[token]}
