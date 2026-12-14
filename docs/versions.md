# Versions

Pinned on 2026-12-14.

| Component | Version / digest |
|---|---|
| Spark | `spark@sha256:8ca5526e00dbbe4b360245ced4ac2da6f60d195e05d9e088b9eb1426259d93a6` (`3.5.7`) |
| Spark Operator chart | `spark-operator/spark-operator` `2.6.1` |
| Hadoop AWS | `org.apache.hadoop:hadoop-aws:3.3.4` |
| AWS SDK bundle | `com.amazonaws:aws-java-sdk-bundle:1.12.367` |
| SeaweedFS | `chrislusf/seaweedfs@sha256:ac75168c58bd25cb9a01ae7e41647373c53a20894ed5696f3aa2d17f12a29e6f` |
| AWS Emulator | `1.0.1233-1`, RPM SHA256 `3cf84d5220171cb53a6668aef2548af9c718fe52489cb2c2f6456aa797c5cc4f` |
| Python base | `python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016` (`3.12-slim`) |
| boto3 / botocore | `1.43.117` (compatible with `s3fs` / `aiobotocore`) |
| s3fs | `2026.9.0` |
| pyarrow | `26.0.1` |
| pytest | `9.2.0` |

## Notes

- `boto3` is pinned to `1.43.117` because `s3fs`/`aiobotocore` require `botocore<1.43.118`.
- Spark jars are downloaded at submission time via `spark.jars.packages` into `/tmp/.ivy`
  because the Spark image user has an unwritable default Ivy home.
- Spark and the emulator run locally; the port-forward exposes SeaweedFS S3 on host port `8334`
  for verification.
