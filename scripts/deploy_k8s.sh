#!/usr/bin/env bash
set -euo pipefail

GRAFANA_ADMIN_USER="${GRAFANA_ADMIN_USER:-admin}"
GRAFANA_ADMIN_PASSWORD="${GRAFANA_ADMIN_PASSWORD:-}"

if [[ -z "${GRAFANA_ADMIN_PASSWORD}" ]]; then
  GRAFANA_ADMIN_PASSWORD="$(python - <<'PY'
import secrets
print(secrets.token_urlsafe(18))
PY
)"
  echo "Generated Grafana admin password for this deployment."
fi

./scripts/build_k8s_images.sh

kubectl create secret generic grafana-admin \
  --from-literal=admin-user="${GRAFANA_ADMIN_USER}" \
  --from-literal=admin-password="${GRAFANA_ADMIN_PASSWORD}" \
  --dry-run=client -o yaml | kubectl apply -f -

kubectl apply -f k8s/test-reports-pvc.yaml
kubectl apply -f k8s/observability-configmap.yaml
kubectl apply -f k8s/redis-deployment.yaml
kubectl apply -f k8s/rabbitmq-deployment.yaml
kubectl apply -f k8s/simulator-deployment.yaml
kubectl apply -f k8s/orchestrator-deployment.yaml
kubectl apply -f k8s/test-runner-job.yaml
kubectl apply -f k8s/metrics-deployment.yaml
kubectl apply -f k8s/prometheus-deployment.yaml
kubectl apply -f k8s/grafana-deployment.yaml

echo "Grafana admin user: ${GRAFANA_ADMIN_USER}"
echo "Grafana admin password: ${GRAFANA_ADMIN_PASSWORD}"
