from __future__ import annotations

import configparser
from pathlib import Path

import boto3
import pytest
from s3fs import S3FileSystem

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / ".runtime" / "aws-emulator" / "9297"


@pytest.fixture(scope="session")
def emulator_settings():
    parser = configparser.ConfigParser()
    if not parser.read(RUNTIME / "emulator_credentials"):
        raise FileNotFoundError("Run 'make up' first; emulator credentials are missing")
    section = parser.sections()[0]
    return {
        "endpoint_url": "https://127.0.0.1:9297",
        "verify": str(RUNTIME / "ca.pem"),
        "region_name": "us-east-1",
        "aws_access_key_id": parser.get(section, "aws_access_key_id"),
        "aws_secret_access_key": parser.get(section, "aws_secret_access_key"),
    }


@pytest.fixture(scope="session")
def emr_client(emulator_settings):
    return boto3.client("emr", **emulator_settings)


@pytest.fixture(scope="session")
def emr_s3(emulator_settings):
    return boto3.client("s3", **emulator_settings)


@pytest.fixture(scope="session")
def iam_client(emulator_settings):
    return boto3.client("iam", **emulator_settings)


@pytest.fixture(scope="session")
def spark_output_fs():
    return S3FileSystem(
        key="admin",
        secret="secret",
        client_kwargs={
            "endpoint_url": "http://127.0.0.1:8334",
            "region_name": "us-east-1",
        },
    )
