import json
import base64
import boto3
import os
from datetime import datetime

# Configs
s3_client = boto3.client('s3', region_name='us-east-1')

S3_BUCKET = os.environ.get('S3_BUCKET', 'bucket-de-arquivos')

def receber_arquivo(event):
    # decodifica o body que o API gateway entrega como base64
        body = base64.b64decode(event["body"])
        print("[INFO] Iniciando recebimento de arquivo via API Gateway")
        
        # pega o content-type pra achar o boundary(um separador entre os campos do multipart/form-data)
        content_type = event["headers"].get("Content-Type") or event["headers"].get("content-type")
        print(f"[DEBUG] Content-Type detectado: {content_type}")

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
            print("[ERROR] Arquivo não encontrado no upload")
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Arquivo não encontrado no upload"})
            }
        
        
        destino = f"uploads/{file_name}"
        print(f"[INFO] Salvando arquivo no S3 em: {destino}")

        # upload no S3
        s3_client.put_object(
            Bucket=S3_BUCKET,
            Key=destino,
            Body=file_content,
            ContentType=content_type
        )

        print("[INFO] Upload no S3 concluido com sucesso")
        return destino
