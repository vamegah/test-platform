#!/usr/bin/env bash
set -euo pipefail

SUITE="${1:-all}"
BASE_URL="${TARGET_BASE_URL:-http://localhost:8080}"
RABBITMQ_HOST="${RABBITMQ_HOST:-localhost}"

pytest "automation_framework/tests/${SUITE/all/}" \
  --sut-base-url="${BASE_URL}" \
  --rabbitmq-host="${RABBITMQ_HOST}" \
  --junitxml="reports/${SUITE}-results.xml"
