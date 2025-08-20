import os
import json
import base64
import boto3
import mimetypes
from email.parser import BytesParser
from email.policy import default
from datetime import datetime
import uuid
import re

# -------- CONFIGURAÇÃO --------
# Nome do bucket lido da variável de ambiente (configure na Lambda como BUCKET_NAME)
BUCKET_NAME = os.environ.get("BUCKET_NAME")

# Cliente S3 usando a role da Lambda
s3 = boto3.client("s3")

# -------- FUNÇÕES AUXILIARES --------
def response(status: int, body: dict):
    """Monta a resposta HTTP que o API Gateway entende."""
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, ensure_ascii=False)
    }

def sanitize_filename(name: str) -> str:
    """Remove caracteres perigosos e normaliza o nome do arquivo."""
    name = os.path.basename(name or "")
    name = re.sub(r'[^A-Za-z0-9._-]+', '_', name).strip("._")
    return name or f"upload_{uuid.uuid4().hex}"

def build_key(filename: str) -> str:
    """Gera a chave direto na raiz do bucket"""
    uid = uuid.uuid4().hex
    return f"{uid}_{filename}"

def parse_multipart(body_bytes: bytes, content_type_header: str):
    """
    Faz o parse do corpo multipart para extrair o arquivo do campo 'file'.
    Retorna (nome_arquivo, bytes_arquivo, content_type_arquivo).
    """
    preamble = f"Content-Type: {content_type_header}\r\n\r\n".encode()
    msg = BytesParser(policy=default).parsebytes(preamble + body_bytes)

    # Percorre todas as partes do multipart
    for part in msg.iter_parts():
        name = part.get_param("name", header="content-disposition")
        filename = part.get_filename()
        if (name == "file" and filename) or filename:
            return filename, part.get_payload(decode=True), part.get_content_type()

    return None, None, None

# -------- HANDLER PRINCIPAL --------
def lambda_handler(event, context):
    """Função chamada pelo API Gateway."""
    # 1) Verifica se o bucket está configurado
    if not BUCKET_NAME:
        return response(500, {"error": "Variável de ambiente BUCKET_NAME não configurada."})

    try:
        # 2) Normaliza headers e verifica Content-Type
        headers = { (k or "").lower(): v for k, v in (event.get("headers") or {}).items() }
        content_type = headers.get("content-type") or ""
        if "multipart/form-data" not in content_type.lower():
            return response(400, {"error": "Content-Type inválido. Use multipart/form-data."})

        # 3) Decodifica o corpo recebido (o API Gateway envia base64 se isBase64Encoded=True)
        raw_body = event.get("body") or ""
        body_bytes = base64.b64decode(raw_body) if event.get("isBase64Encoded") else raw_body.encode()

        # 4) Extrai nome, conteúdo e content-type da parte 'file'
        filename, file_bytes, part_ct = parse_multipart(body_bytes, content_type)
        if not filename or not file_bytes:
            return response(400, {"error": "Arquivo não encontrado no campo 'file'."})

        # 5) Ajusta nome e monta chave no S3
        safe_name = sanitize_filename(filename)
        key = build_key(safe_name)
        final_ct = part_ct or mimetypes.guess_type(safe_name)[0] or "application/octet-stream"

        # 6) Faz o upload no S3
        s3.put_object(Bucket=BUCKET_NAME, Key=key, Body=file_bytes, ContentType=final_ct)

        # 7) Retorna sucesso
        return response(200, {
            "message": "Upload realizado com sucesso",
            "file": safe_name,
            "key": key
        })

    except Exception as e:
        # 8) Em caso de erro, loga no CloudWatch e retorna 500
        print("Erro no Lambda:", str(e))
        return response(500, {"error": str(e)})