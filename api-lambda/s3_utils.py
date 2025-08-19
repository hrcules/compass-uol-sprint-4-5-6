import os
import boto3

s3 = boto3.client("s3")

BUCKET_NAME = os.environ.get("BUCKET_NAME")

def upload_file(file_name, file_content, content_type=None):
    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=file_name,
        Body=file_content,
        ContentType=content_type
    )