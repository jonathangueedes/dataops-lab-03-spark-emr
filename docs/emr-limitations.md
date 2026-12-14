# EMR and Spark limitations

## Real compute vs API fidelity

This lab deliberately separates two paths:

1. **Real compute:** a PySpark job runs on Kubernetes via Spark Operator and writes Parquet to
   SeaweedFS through the S3A connector. This is genuine distributed Spark.
2. **API fidelity:** EMR API calls (`RunJobFlow`, `AddJobFlowSteps`, `DescribeCluster`,
   `TerminateJobFlows`) run against the official AWS Emulator. This validates control-plane
   behavior and Airflow integration patterns, not a real EMR cluster.

## AWS Emulator EMR gaps

- The emulator's Spark engine is an in-process Python engine, not distributed Spark.
- Only Python applications stored in the emulator's object store can run as steps.
- Scala/JAR applications, streaming, and MLlib are not supported.
- The emulator is in-memory and single-account/region; it does not enforce IAM policies.
- `RunJobFlow` validates instance profile ARNs, so IAM roles and an instance profile are created
  by the test before submitting a cluster.

## S3 data plane

Spark reads/writes `s3a://curated/wordcount/` against an in-cluster SeaweedFS Service. The host
firewalld blocks pod-to-host connections, so the host verifies output through a
`kubectl port-forward` on port `8334`. Querying the Spark output through Trino would require
deploying Nessie/Trino inside minikube; that is intentionally left out of this lab and documented
as a follow-up.
