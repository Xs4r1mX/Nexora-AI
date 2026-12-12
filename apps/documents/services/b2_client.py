
import boto3
from botocore.config import Config
from django.conf import settings

from common.exceptions import DocumentConfigurationException


def get_b2_client():
    required_settings = {
        "B2_KEY_ID": settings.B2_KEY_ID,
        "B2_APPLICATION_KEY": settings.B2_APPLICATION_KEY,
        "B2_REGION": settings.B2_REGION,
        "B2_ENDPOINT_URL": settings.B2_ENDPOINT_URL,
    }

    missing_settings = [
        name
        for name, value in required_settings.items()
        if not value
    ]

    if missing_settings:
        raise DocumentConfigurationException(
            f"Missing B2 configuration: {', '.join(missing_settings)}"
        )

    return boto3.client(
        "s3",
        endpoint_url=settings.B2_ENDPOINT_URL,
        aws_access_key_id=settings.B2_KEY_ID,
        aws_secret_access_key=settings.B2_APPLICATION_KEY,
        region_name=settings.B2_REGION,
        config=Config(
            signature_version="s3v4",
        ),
    )
