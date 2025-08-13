import json
import base64
import boto3
import cgi
from datetime import datetime
import os
import io


# Configs

s3_client = boto3.client('s3')

S3_BUCKET = os.environ.get('S3_BUCKET', 'bucket-de-arquivos')

def lambda_handler(event, context):
    try:
        # decodifica o body que o API gateway entrega como base64
        body = base64.b64decode(event["body"])
        
        # pega o content-type pra achar o boundary(um separador entre os campos do multipart/form-data)
        content_type = event["headers"].get("Content-Type") or event["headers"].get("content-type")
        boundary = content_type.split("boundary=")[-1].encode()

        # separa as partes do multipart pelo boundary
        parts = body.split(b"--" + boundary)

        file_name = None
        file_content = None

        # percorre o formulário
        for part in parts:
            if b'Content-Disposition' in part and b'name="file"' in part:
                headers, file_data = part.split(b"\r\n\r\n", 1)
                file_data = file_data.rstrip(b"\r\n--")
                
                # pega o nome do arquivo
                for header_line in headers.split(b"\r\n"):
                    if b"filename=" in header_line:
                        file_name = header_line.split(b'filename=')[1].strip().strip(b'"').decode()

                file_content = file_data

        if not file_name or not file_content:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Arquivo não encontrado no upload"})
            }

        # upload no S3
        s3_client.put_object(
            Bucket=S3_BUCKET,
            Key=file_name,
            Body=file_content
        )

        return {
            "statusCode": 200,
            "body": json.dumps({"message": "Upload realizado com sucesso", "file": file_name})
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
