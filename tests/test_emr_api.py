from __future__ import annotations

import time
import uuid

from botocore.exceptions import ClientError

BUCKET = "emr-labs"
SCRIPT_KEY = "wordcount.py"
SCRIPT = "from pyspark.sql import SparkSession\nSparkSession.builder.getOrCreate().range(5).count()\n"


def _trust(service: str) -> str:
    import json

    return json.dumps(
        {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Principal": {"Service": service},
                    "Action": "sts:AssumeRole",
                }
            ],
        }
    )


def _ensure_iam(iam):
    for name, service in (
        ("EMR_DefaultRole", "elasticmapreduce.amazonaws.com"),
        ("EMR_EC2_DefaultRole", "ec2.amazonaws.com"),
    ):
        try:
            iam.create_role(RoleName=name, AssumeRolePolicyDocument=_trust(service))
        except ClientError as exc:
            if exc.response["Error"]["Code"] != "EntityAlreadyExists":
                raise
    try:
        iam.create_instance_profile(InstanceProfileName="EMR_EC2_DefaultRole")
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "EntityAlreadyExists":
            raise
    try:
        iam.add_role_to_instance_profile(
            InstanceProfileName="EMR_EC2_DefaultRole",
            RoleName="EMR_EC2_DefaultRole",
        )
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "LimitExceeded":
            raise


def _ensure_bucket(s3):
    try:
        s3.head_bucket(Bucket=BUCKET)
    except ClientError:
        s3.create_bucket(Bucket=BUCKET)


def test_emr_api_lifecycle(emr_client, emr_s3, iam_client):
    _ensure_iam(iam_client)
    _ensure_bucket(emr_s3)
    emr_s3.put_object(Bucket=BUCKET, Key=SCRIPT_KEY, Body=SCRIPT.encode())

    name = f"lab-emr-{uuid.uuid4().hex[:8]}"
    cluster = emr_client.run_job_flow(
        Name=name,
        ReleaseLabel="emr-7.0.0",
        Instances={
            "MasterInstanceType": "m5.xlarge",
            "SlaveInstanceType": "m5.xlarge",
            "InstanceCount": 1,
            "KeepJobFlowAliveWhenNoSteps": False,
        },
        JobFlowRole="arn:aws:iam::000000000000:instance-profile/EMR_EC2_DefaultRole",
        ServiceRole="arn:aws:iam::000000000000:role/EMR_DefaultRole",
        VisibleToAllUsers=True,
    )
    cluster_id = cluster["JobFlowId"]

    try:
        steps = emr_client.add_job_flow_steps(
            JobFlowId=cluster_id,
            Steps=[
                {
                    "Name": "spark-step",
                    "ActionOnFailure": "TERMINATE_JOB_FLOW",
                    "HadoopJarStep": {
                        "Jar": "command-runner.jar",
                        "Args": ["spark-submit", f"s3://{BUCKET}/{SCRIPT_KEY}"],
                    },
                }
            ],
        )
        assert len(steps["StepIds"]) == 1

        status = None
        for _ in range(30):
            status = emr_client.describe_cluster(ClusterId=cluster_id)["Cluster"][
                "Status"
            ]["State"]
            if status in {"TERMINATED", "TERMINATED_WITH_ERRORS", "WAITING"}:
                break
            time.sleep(1)
        assert status in {"TERMINATED", "TERMINATED_WITH_ERRORS", "WAITING"}
    finally:
        emr_client.terminate_job_flows(JobFlowIds=[cluster_id])
        emr_s3.delete_object(Bucket=BUCKET, Key=SCRIPT_KEY)
