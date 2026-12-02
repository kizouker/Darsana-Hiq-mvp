#!/bin/bash
# Prometheus + Grafana in one Podman pod (same pattern as java-lab).
# Start the gateway first with --host 0.0.0.0 so the Podman VM can reach it.
# Usage: ./monitoring/monitoring.sh [start|stop]
set -eu
M="$(cd "$(dirname "$0")" && pwd)"
POD=canlab-monitor
if [ "${1:-start}" = stop ]; then podman pod rm -f "$POD"; exit 0; fi
podman pod rm -f "$POD" >/dev/null 2>&1 || true
podman pod create --name "$POD" -p 127.0.0.1:9090:9090 -p 127.0.0.1:3000:3000 >/dev/null
podman run -d --pod "$POD" --name canlab-prometheus \
  -v "$M/prometheus.yml:/etc/prometheus/prometheus.yml:ro" docker.io/prom/prometheus:v2.55.1 >/dev/null
podman run -d --pod "$POD" --name canlab-grafana \
  -e GF_AUTH_ANONYMOUS_ENABLED=true -e GF_AUTH_ANONYMOUS_ORG_ROLE=Admin -e GF_AUTH_DISABLE_LOGIN_FORM=true \
  -v "$M/grafana/provisioning:/etc/grafana/provisioning:ro" \
  -v "$M/grafana/dashboards:/var/lib/grafana/dashboards:ro" docker.io/grafana/grafana-oss:11.3.0 >/dev/null
echo "Grafana:    http://127.0.0.1:3000/d/canlab"
echo "Prometheus: http://127.0.0.1:9090/targets"
