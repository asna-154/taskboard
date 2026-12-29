#!/bin/bash
# Starts the four monitoring containers on the master machine.
# Safe to run again: data stays in the Docker volumes.
# Usage: GRAFANA_PASSWORD='choose-one' ./run-monitoring.sh
set -e
: "${GRAFANA_PASSWORD:?Set GRAFANA_PASSWORD first}"
cd "$(dirname "$0")"

docker network create monitoring 2>/dev/null || true
docker volume create prometheus-data
docker volume create grafana-data
docker rm -f prometheus alertmanager blackbox grafana 2>/dev/null || true

docker run -d --name blackbox --network monitoring --restart unless-stopped \
  prom/blackbox-exporter

docker run -d --name alertmanager --network monitoring --restart unless-stopped \
  -v "$PWD/alertmanager.yml:/etc/alertmanager/alertmanager.yml:ro" \
  prom/alertmanager

docker run -d --name prometheus --network monitoring --restart unless-stopped \
  -p 9090:9090 \
  -v "$PWD/prometheus.yml:/etc/prometheus/prometheus.yml:ro" \
  -v "$PWD/alerts.yml:/etc/prometheus/alerts.yml:ro" \
  -v prometheus-data:/prometheus \
  prom/prometheus

docker run -d --name grafana --network monitoring --restart unless-stopped \
  -p 3000:3000 \
  -e GF_SECURITY_ADMIN_PASSWORD="$GRAFANA_PASSWORD" \
  -v grafana-data:/var/lib/grafana \
  grafana/grafana

docker ps
