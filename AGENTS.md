# AGENTS.md

This repository is the implementation shell for **DataOps Lab 03 — Spark / EMR local**.

Before changing anything, read the umbrella context:

1. <https://github.com/jonathangueedes/dataops/blob/main/AGENTS.md>
2. <https://github.com/jonathangueedes/dataops/blob/main/docs/handoff.md>
3. <https://github.com/jonathangueedes/dataops/blob/main/docs/aws-emulator.md>
4. <https://github.com/jonathangueedes/dataops/blob/main/docs/architecture.md>

5. `SPEC.md` (implementation specification for this lab)

## Local scope

Run real Spark jobs on Kubernetes and compare them with the AWS Emulator's EMR API behavior.

In scope: Spark Operator, PySpark jobs, MinIO S3A, Iceberg output, EMR API lifecycle tests.

## Current state

Shell only. No implementation. `make up` is a placeholder. The README contains the lab architecture in Mermaid.

## Rules

- Real compute runs on Kubernetes. The AWS Emulator EMR path is API fidelity only.
- The emulator's Spark engine is an in-process Python engine; do not use it for real Spark, JAR/Scala jobs, streaming, or MLlib.
- Use MinIO, not the emulator's S3, for real Spark S3A workloads.
- Pin Spark, Spark Operator, MinIO, and image versions.
- Update the README Mermaid diagram if the implementation changes the architecture.
- Update the umbrella handoff when the lab state changes.

## Next task

1. Install Spark Operator on minikube.
2. Add MinIO and S3A configuration.
3. Add a PySpark job that writes Iceberg/Parquet to MinIO.
4. Add a smoke test that verifies the output through Trino.
5. Add EMR API lifecycle scripts against the AWS Emulator.
6. Document the real-compute vs API-fidelity split.
