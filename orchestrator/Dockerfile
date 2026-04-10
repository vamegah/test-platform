FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy

WORKDIR /app

COPY orchestrator/requirements.txt /tmp/orchestrator-requirements.txt
COPY automation_framework/requirements.txt /tmp/automation-requirements.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /tmp/orchestrator-requirements.txt \
    && pip install --no-cache-dir -r /tmp/automation-requirements.txt \
    && playwright install --with-deps chromium

COPY orchestrator/app /app/app
COPY automation_framework /app/automation_framework
COPY simulator /app/simulator
COPY observability /app/observability
COPY ai_module /app/ai_module
COPY config /app/config

RUN mkdir -p /app/reports

ENV PYTHONPATH=/app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
