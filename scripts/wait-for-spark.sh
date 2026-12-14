#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

for _ in $(seq 1 180); do
  state="$(kubectl -n dataops get sparkapplication wordcount \
    -o jsonpath='{.status.applicationState.state}' 2>/dev/null || true)"
  case "$state" in
    SUCCEEDED|COMPLETED)
      echo "spark application: $state"
      exit 0
      ;;
    FAILED|FAILED_SUBMISSION)
      echo "spark application: $state" >&2
      kubectl -n dataops logs -l spark-role=driver --tail=100 >&2 || true
      exit 1
      ;;
  esac
  sleep 2
done

echo "timeout waiting for spark application" >&2
exit 1
