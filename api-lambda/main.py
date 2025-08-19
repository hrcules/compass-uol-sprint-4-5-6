import json
import base64
from multipart_utils import parse_multipart
from s3_utils import upload_file

def lambda_handler(event, context):

    body_bytes = base64.b64decode(event["body"])
    headers = event.get("headers", {})
    content_type = headers.get("content-type") or headers.get("Content-Type")

    file = parse_multipart(body_bytes, content_type)
    if not file:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Nenhum arquivo encontrado"})
        }

    upload_file(file["filename"], file["content"], file["content_type"])
    return {
        "statusCode": 200,
        "body": json.dumps({"message": f"Arquivo {file['filename']} enviado com sucesso!"})
    }

