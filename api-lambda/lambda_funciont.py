import json
import boto3
import base64
import cgi
import io

def lambda_handler(event, context):
    s3 = boto3.client("s3")
    bucket_name = "projeto03-bucket"

    body_bytes = base64.b64decode(event["body"])

    content_type = event["headers"].get("Content-Type") or event["headers"].get("content-type")

    if not content_type:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Content-Type header missing"})
        }

    fp = io.BytesIO(body_bytes)

    env = {"REQUEST_METHOD": "POST", "CONTENT_TYPE": content_type}

    form = cgi.FieldStorage(fp=fp, environ=env, keep_blank_values=True)

    file_item = form["file"]

    if not file_item.file:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "File not found in the request"})
        }

    file_content = file_item.file.read()

    file_name = file_item.filename or "uploaded_file"

    s3.put_object(
        Bucket=bucket_name,
        Key=file_name,
        Body=file_content,
        ContentType=file_item.type
    )

    return {
        "statusCode": 200,
        "body": json.dumps({"message": f"Arquivo {file_name} enviado com sucesso!"})
    }
