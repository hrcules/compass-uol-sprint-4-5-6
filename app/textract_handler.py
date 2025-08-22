import boto3
import os
from botocore.exceptions import ClientError
from app.logger import log_event

try:
    session = boto3.Session(profile_name="vitorio")
    textract = session.client("textract", region_name=os.getenv("AWS_REGION"))
except Exception as e:
    textract = boto3.client("textract", region_name=os.getenv("AWS_REGION"))

def analisar_nota_textract(filename):
    log_event(f"Iniciando análise com detect_document_text para {filename}")
    try:
        response = textract.detect_document_text(
            Document={"S3Object": {"Bucket": os.getenv("BUCKET_NAME"), "Name": f"notas/{filename}"}}
        )
    except ClientError as e:
        log_event(f"Erro AWS Textract: {e}")
        raise

    linhas = [block.get("Text", "") for block in response.get("Blocks", []) if block.get("BlockType") == "LINE"]
    texto_completo = "\n".join(linhas)
    
    log_event("Extração de texto bruto concluída.")

    return None, texto_completo