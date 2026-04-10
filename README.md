# Enterprise-Scale Intelligent Test Automation & Validation Platform

Cloud-native validation platform for API, UI, async workflow, resilience, performance, security, accessibility, and database testing with AI-assisted analysis.

## Components

- `orchestrator/`: FastAPI service that launches suites, tracks status in Redis, and exposes Prometheus metrics.
- `automation_framework/`: Pytest-based suite for API, UI, performance, security, async, accessibility, database, and resilience scenarios.
- `simulator/`: Local system-under-test with mock UI, auth flows, async order APIs, and unstable/slow endpoints.
- `observability/`: Prometheus config, report-driven metrics exporter, and log analysis helpers.
- `ai_module/`: OpenAPI test generation, flaky-test analysis, and root-cause suggestion helpers.
- `k8s/`: Kubernetes deployment manifests for orchestrator, simulator, Redis, RabbitMQ, metrics, Prometheus, Grafana, and the runner job.
  Includes Redis, persistent report storage, and observability provisioning for orchestrated runs.

## Quick Start

```bash
docker compose up --build
```

Then:

- Orchestrator API: `http://localhost:8000`
- Simulator: `http://localhost:8080/dashboard`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000`
- RabbitMQ: `http://localhost:15672`

Trigger a full run:

```bash
curl -X POST http://localhost:8000/api/v1/run \
  -H "Content-Type: application/json" \
  -d '{"suite":"all","environment":"staging"}'
```

## Local Commands

```bash
python scripts/preflight_check.py
./scripts/local_setup.sh
./scripts/run_tests.sh all
pytest automation_framework/tests/api --sut-base-url=http://localhost:8080
./scripts/build_k8s_images.sh
./scripts/deploy_k8s.sh
```

Run the preflight check first to confirm Docker daemon access, Kubernetes auth, and Playwright browser launch support on the current machine.

## CI/CD Gates

- Build and dependency installation
- Regression, async, UI, and accessibility test execution
- Performance gate workflow
- Bandit security scan
- Artifact publishing for junit reports

## Kubernetes Observability

- `metrics` exports report-derived Prometheus metrics from the shared test report volume.
- `prometheus` scrapes both the orchestrator and metrics exporter.
- `grafana` is provisioned with a Prometheus datasource and the test platform overview dashboard.

## Kubernetes Deployment Notes

- `./scripts/build_k8s_images.sh` builds the local images expected by the Kubernetes manifests.
- `./scripts/deploy_k8s.sh` creates the Grafana admin secret, applies platform manifests, and prints the generated Grafana password if one was not supplied.
- For `kind` clusters, the image build script also loads the local images into the cluster automatically.
