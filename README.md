# DataOps Lab 03 — Spark / EMR local

[![Status](https://img.shields.io/badge/status-shell-lightgrey)](#)
[![Part of dataops](https://img.shields.io/badge/part%20of-dataops-blue)](https://github.com/jonathangueedes/dataops)

> **Status:** shell. This repository contains the structure and architecture only.
> Part of the [dataops](https://github.com/jonathangueedes/dataops) platform.

## Goal

Run real Spark jobs on Kubernetes and compare them with the AWS Emulator's EMR API behavior.

## Architecture

```mermaid
flowchart TB
  subgraph Real["Real compute"]
    AIR["Airflow"] --> SO["Spark Operator"]
    SO --> JOB["PySpark job"]
    JOB --> MINIO[("MinIO S3A")]
    JOB --> ICE["Iceberg tables"]
  end
  subgraph API["API fidelity"]
    AIR --> EMR["AWS Emulator EMR API"]
    EMR --> LIFE["RunJobFlow / AddJobFlowSteps / DescribeCluster"]
  end
  ICE --> TRINO["Trino"]
  MINIO --> TRINO
  TRINO --> DBT["dbt"]
```

## Scope

- Spark Operator on minikube.
- A PySpark job that reads and writes Iceberg/Parquet in MinIO.
- Spark S3A configuration for MinIO.
- EMR API lifecycle tests against the AWS Emulator.
- A clear separation between real compute and API emulation.

## Repository layout

```text
.
├── spark/         # PySpark jobs and tests
├── manifests/     # Spark Operator, service account, and RBAC
├── emr-api/       # EMR API lifecycle scripts and tests
├── tests/         # smoke tests
├── docs/          # design notes and limitations
├── Makefile
├── .env.example
└── README.md
```

## Acceptance criteria

- The PySpark job completes on Kubernetes and writes output to MinIO.
- The output is queryable through Trino.
- EMR API calls return the expected lifecycle states in the emulator.
- The lab documents which path is "real compute" and which is "API fidelity".

## Out of scope

- Real EMR on EC2 or EMR on EKS.
- Scala/JAR Spark jobs in the emulator.
- Streaming and MLlib.
- Performance tuning at scale.

## Links

- [Umbrella repository](https://github.com/jonathangueedes/dataops)
- [Lab charter](https://github.com/jonathangueedes/dataops/blob/main/labs/03-spark-emr/README.md)
- [Architecture decision: control plane vs data plane](https://github.com/jonathangueedes/dataops/blob/main/docs/decisions/0003-control-data-plane.md)
