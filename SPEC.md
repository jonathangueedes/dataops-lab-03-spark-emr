# SPEC — Lab 03: Spark / EMR local

Status: **specification only**. No implementation yet.

## Goal

Run real Spark jobs on Kubernetes and separately validate the AWS Emulator's EMR API lifecycle. Teach the difference between real compute and API emulation.

## Non-goals

- Real EMR on EC2/EKS.
- Scala/JAR jobs in the emulator.
- Streaming, MLlib, or production-scale tuning.
- Using the emulator as the Spark data plane.

## Architecture

```mermaid
flowchart TB
  subgraph Real["Real compute"]
    AIR["Airflow"] --> SO["Spark Operator"]
    SO --> JOB["PySpark job"]
    JOB --> MINIO[("MinIO S3A")]
    JOB --> OUT[("Parquet output")]
  end
  subgraph API["API fidelity"]
    AIR --> EMR["AWS Emulator EMR API"]
    EMR --> LIFE["RunJobFlow / AddJobFlowSteps / DescribeCluster / Terminate"]
  end
  OUT --> TRINO["Trino"]
  TRINO --> DBT["dbt"]
```

## Locked decisions

- Real Spark runs on Kubernetes with Spark Operator.
- MinIO is the S3A-compatible storage for Spark.
- AWS Emulator EMR is used only for API lifecycle tests.
- The emulator's Spark engine is an in-process Python engine; no distributed Spark, JAR, Scala, streaming, or MLlib.
- Use Parquet for the MVP output; Iceberg can be added later.

## Repository structure to create

```text
.
├── manifests/
│   ├── namespace.yaml
│   ├── spark-operator-values.yaml
│   ├── rbac.yaml
│   └── networkpolicy.yaml
├── spark/
│   ├── jobs/
│   │   ├── wordcount.py
│   │   └── ingest_parquet.py
│   ├── conf/
│   │   └── spark-defaults.conf
│   └── applications/
│       └── wordcount-application.yaml
├── emr-api/
│   ├── run_job_flow.sh
│   ├── add_steps.sh
│   ├── describe_cluster.sh
│   └── terminate_cluster.sh
├── tests/
│   ├── test_spark_job.sh
│   ├── test_trino_output.sh
│   └── test_emr_api.sh
├── scripts/
│   ├── up.sh
│   ├── submit-job.sh
│   ├── verify-output.sh
│   └── down.sh
├── docs/
│   ├── emr-limitations.md
│   └── versions.md
└── Makefile
```

## Runtime contract

| Component | Required behavior |
|---|---|
| Spark Operator | Installed by Helm chart, pinned version |
| Namespace | `spark` |
| Spark job | `SparkApplication` with 2 executors max, 1 core, 1 GB memory each |
| S3A endpoint | `http://minio:9000` |
| S3A path style | `true` |
| Credentials | From env only; never committed |
| Output | `s3a://curated/wordcount/` in Parquet |
| EMR endpoint | AWS Emulator HTTPS endpoint with generated credentials |

## Implementation tasks

1. Pin Spark, Spark Operator, MinIO, and AWS Emulator versions.
2. Install Spark Operator on minikube.
3. Configure namespace, RBAC, and NetworkPolicy.
4. Configure S3A for MinIO (`fs.s3a.endpoint`, path-style, credentials, `fs.s3a.aws.credentials.provider`).
5. Add a PySpark job that reads a small input and writes Parquet to MinIO.
6. Submit the job with SparkApplication and wait for completion.
7. Verify output with Trino.
8. Upload a small Python Spark application to the emulator's S3.
9. Run EMR API lifecycle: `RunJobFlow`, `AddJobFlowSteps`, `DescribeCluster`, `TerminateJobFlows`.
10. Document emulator limitations and S3A differences.
11. Add teardown/rebuild verification.

## Test plan

| Test | Expected result |
|---|---|
| SparkApplication | Completes successfully |
| Output in MinIO | Parquet exists |
| Query via Trino | Expected row count |
| Invalid S3A endpoint | Failure is visible in driver logs |
| EMR `RunJobFlow` | Cluster ID returned |
| EMR `AddJobFlowSteps` | Steps accepted |
| EMR `DescribeCluster` | Lifecycle states progress to a terminal state |
| EMR `TerminateJobFlows` | Cluster terminates |
| Secret scan | No credentials in repo |

## Definition of done

- A real PySpark job runs on Kubernetes and writes Parquet to MinIO.
- Output is queryable through Trino.
- EMR API lifecycle is exercised against the emulator.
- The README explains the real-compute vs API-fidelity split.
- No secrets or real credentials are committed.

## Open decisions for the implementer

- Spark and Spark Operator versions.
- Executor resource limits for the laptop.
- Parquet-only MVP vs Iceberg output.
- Whether to include an Airflow DAG hook now or leave it for Lab 04.

## References

- `AGENTS.md`
- `docs/handoff.md`
- `docs/aws-emulator.md`
- Spark Operator and Spark S3A documentation.
