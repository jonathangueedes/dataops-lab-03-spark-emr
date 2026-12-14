# AGENTS.md

This repository is the implementation of **DataOps Lab 03 — Spark / EMR local**.

Before changing anything, read the umbrella context:

1. <https://github.com/jonathangueedes/dataops/blob/main/AGENTS.md>
2. <https://github.com/jonathangueedes/dataops/blob/main/docs/handoff.md>
3. <https://github.com/jonathangueedes/dataops/blob/main/docs/aws-emulator.md>
4. `SPEC.md` and `docs/emr-limitations.md`

## Local scope

Real Spark on Kubernetes with Spark Operator and S3A output to SeaweedFS, plus EMR API lifecycle
tests against the AWS Emulator.

## Current state

Implemented. `make up` deploys Spark Operator, SeaweedFS, the Spark job and the emulator, then
port-forwards SeaweedFS S3 to host port 8334. `make test` passes.

## Rules

- Real compute runs on Kubernetes; the emulator EMR path is API fidelity only.
- Do not use the emulator's Spark as real Spark.
- Pin Spark image digest, Spark Operator chart version, Hadoop AWS jars, and emulator RPM checksum.
- Use the `spark-operator-spark` service account created by the Helm chart.
- Set `spark.jars.ivy=/tmp/.ivy` so jar downloads are writable.
- Verify output through the port-forward; no real AWS credentials.
- Update the README Mermaid diagram and umbrella handoff when the architecture changes.

## Commands

```bash
make up
make test
make down
make lint
```

## Known constraints

- No Scala/JAR, streaming, or MLlib in the emulator.
- Trino query of Spark output is not implemented (pod-to-host is blocked by firewalld).
- `boto3` is pinned to `1.43.117` for `s3fs` compatibility.
