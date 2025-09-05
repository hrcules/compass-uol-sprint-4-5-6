import boto3
import json
import logging
from nlp_processor import tratar_dados

logger = logging.getLogger()
logger.setLevel(logging.INFO)

textract = boto3.client('textract', region_name="us-east-1")

def usar_textract(file_key, bucket_name):
    logger.info(f"[INFO] Iniciando processamento com Textract para: {file_key}")

    logger.info(f"Processando arquivo: {file_key}")
    doctext_response = textract.detect_document_text(Document={"S3Object": {"Bucket": bucket_name, "Name": file_key}})
    
    if doctext_response:
        logger.info("[INFO] Resposta do Textract recebida com sucesso")

    campos_montados, texto_bruto = montar_campos_texto(doctext_response)
    logger.info(f"[DEBUG] Linhas extraidas do documento: {campos_montados}")

    dados_extraidos_spacy = tratar_dados(campos_montados)
    logger.info(f"[INFO] Dados estruturados via NLP: {json.dumps(dados_extraidos_spacy, indent=2, ensure_ascii=False)}")


    return dados_extraidos_spacy, texto_bruto



def montar_campos_texto(doctext_response):
    blocks = doctext_response.get("Blocks", [])
    lines = [
        line_block.get('Text', '')
        for line_block in blocks
        if line_block.get('BlockType') == 'LINE' and line_block.get('Text')
    ]

    return lines, "\n".join(lines)
