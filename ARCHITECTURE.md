# Architecture Overview

## Flow

1. The FastAPI orchestrator accepts a suite request and persists run metadata in Redis.
2. The orchestrator executes the requested Pytest suite set against the local simulator and RabbitMQ broker.
3. JUnit XML reports are written to the shared `reports/` volume.
4. The metrics collector reads those reports and exposes Prometheus metrics.
5. Grafana and log analysis consume those signals for flaky-test and anomaly review.

## Runtime Topology

- `orchestrator`: control plane and metrics endpoint
- `simulator`: mock business services, dashboard UI, auth flows, unstable endpoints
- `rabbitmq`: async event broker for queue tests
- `redis`: run state storage
- `metrics`: report scraper exporting Prometheus metrics
- `prometheus` and `grafana`: observability layer

## Kubernetes Rollout

1. Local images are built with `scripts/build_k8s_images.sh`.
2. For `kind`, those images are loaded into the cluster automatically.
3. `scripts/deploy_k8s.sh` creates the Grafana admin secret and applies the platform plus observability manifests.
4. Prometheus scrapes `orchestrator` and `metrics`, while Grafana provisions the Prometheus datasource and dashboard on startup.

## Validation Coverage

- API and contract testing against simulator order and user endpoints
- UI and accessibility validation against the dashboard
- Async queue and idempotency checks using RabbitMQ
- Performance gate using simulator latency thresholds
- Security tests for auth and suspicious input rejection
- Database and ETL validation using isolated SQLite fixtures
- Resilience tests against slow and unstable service behavior

## AI Layer

- OpenAPI parser plus AI-assisted test generation fallback
- JUnit-based flaky detection
- Failure categorization and remediation suggestions
