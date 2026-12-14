#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

mkdir -p .runtime

if [[ -f .runtime/port-forward.pid ]]; then
  kill "$(cat .runtime/port-forward.pid)" 2>/dev/null || true
fi

nohup kubectl -n dataops port-forward svc/seaweedfs 8334:8333 \
  > .runtime/port-forward.log 2>&1 &
echo $! > .runtime/port-forward.pid

for _ in $(seq 1 30); do
  if curl -s -o /dev/null http://127.0.0.1:8334/; then
    echo "ready: seaweedfs port-forward on 8334"
    exit 0
  fi
  sleep 1
done

echo "port-forward failed" >&2
exit 1
