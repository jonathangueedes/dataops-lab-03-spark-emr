#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

if [[ -f .runtime/port-forward.pid ]]; then
  kill "$(cat .runtime/port-forward.pid)" 2>/dev/null || true
  rm -f .runtime/port-forward.pid
fi

kubectl delete -f manifests/spark-application.yaml --ignore-not-found=true >/dev/null 2>&1 || true
kubectl delete namespace dataops --ignore-not-found=true >/dev/null 2>&1 || true
helm uninstall spark-operator --namespace spark-operator >/dev/null 2>&1 || true
kubectl delete namespace spark-operator --ignore-not-found --wait=false >/dev/null 2>&1 || true
docker stop dataops-emulator >/dev/null 2>&1 || true
rm -rf .runtime
