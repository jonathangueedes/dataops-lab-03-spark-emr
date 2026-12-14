# DataOps Lab 03 — Spark / EMR local

[![Status](https://img.shields.io/badge/status-implemented-brightgreen)](#)
[![Part of dataops](https://img.shields.io/badge/part%20of-dataops-blue)](https://github.com/jonathangueedes/dataops)

> **Status:** implemented. Part of the [dataops](https://github.com/jonathangueedes/dataops) platform.

## Goal

Run real Spark on Kubernetes and separately validate the AWS Emulator's EMR API lifecycle.

## Architecture

```mermaid
flowchart TB
  subgraph Real["Real compute"]
    OP[Spark Operator] --> JOB[PySpark job]
    JOB -->|S3A| SW[("SeaweedFS in minikube")]
  end
  subgraph API["API fidelity"]
    TEST[pytest] --> EMR["AWS Emulator EMR API"]
    EMR --> LIFE["RunJobFlow / AddJobFlowSteps / DescribeCluster / Terminate"]
  end
  SW -. "port-forward 8334" .-> VERIFY["Host verification"]
```

## Quickstart

```bash
minikube start --driver=docker
make up     # Spark Operator, SeaweedFS, Spark job, AWS Emulator, port-forward
make test   # verify Spark Parquet output and EMR API lifecycle
make down
```

## What runs

- Spark `3.5.7` on minikube via Spark Operator chart `2.6.1`.
- A PySpark job that writes word counts as Parquet to `s3a://curated/wordcount/`.
- AWS Emulator `1.0.1233` in Docker for EMR API tests.
- SeaweedFS as the S3-compatible data plane inside minikube.

## Tests

| Test | Expected result |
|---|---|
| SparkApplication | Reaches `COMPLETED` |
| Output Parquet | 3 aggregated rows: hello=2, world=2, dataops=1 |
| EMR `RunJobFlow` | Cluster ID returned |
| EMR `AddJobFlowSteps` | Step ID returned |
| EMR `DescribeCluster` | Reaches a terminal/WAITING state |
| EMR `TerminateJobFlows` | Cluster terminated |

## Limitations

- The emulator's Spark engine is not distributed Spark; only Python steps are supported there.
- Real compute is the Spark Operator path; EMR API tests validate control-plane behavior only.
- Host firewalld blocks pod-to-host connections, so verification uses a port-forward.
- Querying Spark output through Trino is deferred to a future lab (requires Nessie/Trino in-cluster).
- No real AWS credentials or customer data.

## Links

- [Umbrella repository](https://github.com/jonathangueedes/dataops)
- [Implementation specification](SPEC.md)
- [EMR limitations](docs/emr-limitations.md)
- [Versions](docs/versions.md)
