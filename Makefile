.PHONY: help setup up down test test-api test-ui test-performance test-security \
        test-resilience test-db test-accessibility test-events \
        flaky-analysis k8s-build k8s-deploy lint preflight

help:
	@echo "Available targets:"
	@echo "  setup              Install all dependencies and Playwright"
	@echo "  preflight          Check Docker, K8s, and Playwright readiness"
	@echo "  up                 Start all services with docker compose"
	@echo "  down               Stop all services"
	@echo "  test               Run all test suites"
	@echo "  test-api           Run API and contract tests"
	@echo "  test-ui            Run UI and accessibility tests"
	@echo "  test-performance   Run performance/load tests"
	@echo "  test-security      Run security/auth tests"
	@echo "  test-resilience    Run resilience/chaos tests"
	@echo "  test-db            Run database/ETL tests"
	@echo "  test-accessibility Run accessibility tests"
	@echo "  test-events        Run event-driven/async tests"
	@echo "  flaky-analysis     Analyse JUnit reports for flaky tests"
	@echo "  lint               Run bandit SAST scan"
	@echo "  k8s-build          Build and load K8s images"
	@echo "  k8s-deploy         Deploy to Kubernetes"

BASE_URL ?= http://localhost:8080
RABBITMQ_HOST ?= localhost
ENV ?= sit
REPORTS_DIR ?= reports

setup:
	./scripts/local_setup.sh

preflight:
	python scripts/preflight_check.py

up:
	docker compose up --build

down:
	docker compose down

test:
	mkdir -p $(REPORTS_DIR)
	PYTHONPATH=. pytest automation_framework/tests \
		--sut-base-url=$(BASE_URL) \
		--rabbitmq-host=$(RABBITMQ_HOST) \
		--env=$(ENV) \
		--junitxml=$(REPORTS_DIR)/all-results.xml

test-api:
	PYTHONPATH=. pytest automation_framework/tests/api automation_framework/tests/api \
		--sut-base-url=$(BASE_URL) --env=$(ENV) --junitxml=$(REPORTS_DIR)/api-results.xml

test-ui:
	PYTHONPATH=. pytest automation_framework/tests/ui automation_framework/tests/accessibility \
		--sut-base-url=$(BASE_URL) --env=$(ENV) --junitxml=$(REPORTS_DIR)/ui-results.xml

test-performance:
	PYTHONPATH=. pytest automation_framework/tests/performance -m performance \
		--sut-base-url=$(BASE_URL) --env=$(ENV) --junitxml=$(REPORTS_DIR)/performance-results.xml

test-security:
	PYTHONPATH=. pytest automation_framework/tests/security -m security \
		--sut-base-url=$(BASE_URL) --env=$(ENV) --junitxml=$(REPORTS_DIR)/security-results.xml

test-resilience:
	PYTHONPATH=. pytest automation_framework/tests/resilience -m resilience \
		--sut-base-url=$(BASE_URL) --env=$(ENV) --junitxml=$(REPORTS_DIR)/resilience-results.xml

test-db:
	PYTHONPATH=. pytest automation_framework/tests/db \
		--env=$(ENV) --junitxml=$(REPORTS_DIR)/db-results.xml

test-accessibility:
	PYTHONPATH=. pytest automation_framework/tests/accessibility \
		--sut-base-url=$(BASE_URL) --env=$(ENV) --junitxml=$(REPORTS_DIR)/accessibility-results.xml

test-events:
	PYTHONPATH=. pytest automation_framework/tests/event_driven \
		--sut-base-url=$(BASE_URL) --rabbitmq-host=$(RABBITMQ_HOST) \
		--env=$(ENV) --junitxml=$(REPORTS_DIR)/events-results.xml

flaky-analysis:
	PYTHONPATH=. python - <<'EOF'
	import glob, json
	from ai_module.flaky_detector.analyze_results import detect_flaky_tests, detect_flaky_tests_across_runs
	reports = glob.glob("$(REPORTS_DIR)/*.xml")
	for r in reports:
	    flaky = detect_flaky_tests(r)
	    if flaky:
	        print(f"{r}: {json.dumps(flaky, indent=2)}")
	if len(reports) > 1:
	    cross = detect_flaky_tests_across_runs(reports)
	    print("Cross-run analysis:", json.dumps(cross, indent=2))
	EOF

lint:
	bandit -r orchestrator simulator automation_framework -ll

k8s-build:
	./scripts/build_k8s_images.sh

k8s-deploy:
	kubectl apply -f k8s/orchestrator-secrets.yaml
	./scripts/deploy_k8s.sh
