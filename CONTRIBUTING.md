# Contributing

## Local Setup

```bash
./scripts/local_setup.sh       # create venv, install all deps, install Playwright
python scripts/preflight_check.py  # verify Docker, K8s, and Playwright are ready
docker compose up --build      # start all services
```

## Running Tests

```bash
# All suites via orchestrator API
curl -X POST http://localhost:8000/api/v1/run \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $ORCHESTRATOR_API_KEY" \
  -d '{"suite":"all","environment":"sit"}'

# Direct pytest (faster for development)
pytest automation_framework/tests/api --sut-base-url=http://localhost:8080
pytest automation_framework/tests/performance -m performance
pytest automation_framework/tests/resilience -m resilience

# Run with parallel workers
pytest automation_framework/tests/api -n auto
```

## Environment Configs

Per-environment settings live in `config/sit.yml`, `config/uat.yml`, and `config/prod.yml`.

Pass `--env sit` (or `uat`/`prod`) to pytest to switch configs. The orchestrator reads `TEST_ENV` from the environment.

To add a new environment:
1. Create `config/<name>.yml` following the existing structure
2. Add the name to `_VALID_NAMED_ENVS` in `automation_framework/conftest.py` and `config/env_config.py`
3. Add a `Literal` entry to `TestRunRequest.environment` in `orchestrator/app/models/test_suite.py`

## Adding a New Test Suite

1. Create `automation_framework/tests/<suite_name>/` with an `__init__.py`
2. Add test files following the `test_*.py` naming convention
3. Register the suite in `TestExecutor.SUITE_PATHS` in `orchestrator/app/core/test_executor.py`
4. Add the suite name to the `Literal` type in `orchestrator/app/api/endpoints.py`
5. Add a marker in `automation_framework/pytest.ini` if needed

## AI Module

- **Test generation**: `python -c "from ai_module.test_generator.generate_tests import generate_tests_from_api_spec; print(generate_tests_from_api_spec('path/to/openapi.yaml'))"`
- **Flaky detection**: `python -c "from ai_module.flaky_detector.analyze_results import detect_flaky_tests; print(detect_flaky_tests('reports/ci-results.xml'))"`
- **Root cause**: `python -c "from ai_module.root_cause.suggest_fixes import suggest_fix; print(suggest_fix('test_name', 'error message'))"`

Set `OPENAI_API_KEY` in `.env` to enable live AI test generation. Without it, the mock generator runs automatically.

## CI/CD

The pipeline runs on every push to `main`/`master` and on all pull requests:

- Regression, async, UI, accessibility, performance, and security suites
- Flaky test analysis on all generated JUnit reports
- Bandit SAST scan
- Artifact upload of all JUnit XML reports

The performance gate workflow (`performance-gate.yml`) runs separately on changes to `simulator/` or `automation_framework/tests/performance/`.

## Kubernetes Deployment

```bash
./scripts/build_k8s_images.sh   # build and load images
kubectl apply -f k8s/orchestrator-secrets.yaml  # create secrets first
./scripts/deploy_k8s.sh         # apply all manifests
```

Edit `k8s/orchestrator-secrets.yaml` with real values before deploying to non-local clusters. Never commit real secrets to version control.
