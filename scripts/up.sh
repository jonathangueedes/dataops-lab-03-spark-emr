#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

if ! minikube status >/dev/null 2>&1; then
  minikube start --driver=docker
fi

kubectl apply -f manifests/namespace.yaml

helm repo add spark-operator https://kubeflow.github.io/spark-operator >/dev/null 2>&1 || true
helm repo update >/dev/null 2>&1
helm upgrade --install spark-operator spark-operator/spark-operator \
  --version 2.6.1 \
  --namespace spark-operator \
  --create-namespace \
  --set spark.jobNamespaces="{dataops}" \
  --set spark.defaultServiceAccount=spark \
  --wait --timeout 5m >/dev/null

docker build -t dataops/spark-py:3.5.7 spark >/dev/null
minikube image load dataops/spark-py:3.5.7

docker build -t dataops/aws-emulator:1.0.1233 emulator >/dev/null

mkdir -p .runtime/aws-emulator
chmod 700 .runtime/aws-emulator

if ! docker ps --format '{{.Names}}' | grep -qx dataops-emulator; then
  docker rm -f dataops-emulator >/dev/null 2>&1 || true
  docker run -d --name dataops-emulator --rm \
    -p 127.0.0.1:9297:9297 \
    -e HOME=/home/emulator \
    -e EMULATOR_BIND_ADDRESS=0.0.0.0 \
    -e EMULATOR_TELEMETRY=off \
    -v "$PWD/.runtime/aws-emulator:/home/emulator/.aws/emulator:z" \
    dataops/aws-emulator:1.0.1233 -p 9297 >/dev/null
fi

for _ in $(seq 1 60); do
  if [[ -f .runtime/aws-emulator/9297/ca.pem ]] \
    && curl -fsS --cacert .runtime/aws-emulator/9297/ca.pem \
      https://127.0.0.1:9297/__admin/health >/dev/null 2>&1; then
    echo "ready: aws-emulator"
    break
  fi
  sleep 1
done

kubectl apply -f manifests/seaweedfs.yaml >/dev/null
kubectl -n dataops rollout status deployment/seaweedfs --timeout=180s >/dev/null
echo "ready: seaweedfs"

kubectl apply -f manifests/spark-application.yaml >/dev/null
bash scripts/wait-for-spark.sh

bash scripts/port-forward.sh
