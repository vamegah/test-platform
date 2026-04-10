#!/usr/bin/env bash
set -euo pipefail

docker build -t orchestrator:latest -f orchestrator/Dockerfile .
docker build -t automation-runner:latest -f automation_framework/Dockerfile.runner .
docker build -t enterprise-test-platform-metrics:latest -f automation_framework/Dockerfile.runner .
docker build -t simulator:latest -f simulator/Dockerfile.sim ./simulator

CURRENT_CONTEXT="$(kubectl config current-context 2>/dev/null || true)"
if [[ "${CURRENT_CONTEXT}" == kind-* ]]; then
  kind load docker-image orchestrator:latest
  kind load docker-image automation-runner:latest
  kind load docker-image enterprise-test-platform-metrics:latest
  kind load docker-image simulator:latest
fi
