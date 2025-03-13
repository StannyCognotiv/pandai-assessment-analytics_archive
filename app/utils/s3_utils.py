import boto3
import os
from datetime import datetime

s3_client = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)
bucket_name = os.getenv("AWS_BUCKET") 

def upload_report_to_s3(user_report_path: str, learner_id: str, test_id: str, test_assignment_id: str, timestamp: datetime) -> str:
    """
    Upload a learner's report to an S3 bucket and return the file URL.

    :param user_report_path: Local file path of the report.
    :param learner_id: Learner's unique identifier.
    :param test_id: Test ID.
    :param test_assignment_id: Test Assignment ID.
    :return: URL of the uploaded report.
    """
    s3_key = f"reports/{learner_id}/{test_id}/{test_assignment_id}/report_{timestamp.strftime('%Y%m%d%H%M%S')}.pdf"

    if not os.path.exists(user_report_path):
        print(f"File not found at path {user_report_path}")

    try:
        s3_client.upload_file(user_report_path, bucket_name, s3_key)

        return s3_key 

    except Exception as e:
        print(f"Error uploading report to S3: {e}")
        return None

def generate_presigned_url(s3_key: str, expiration: int = 3600) -> str:
    try:
        url = s3_client.generate_presigned_url(
            "get_object",
            Params={"Bucket": bucket_name, "Key": s3_key},
            ExpiresIn=expiration
        )
        return url

    except Exception as e:
        print(f"Error generating pre-signed URL: {e}")
        return None