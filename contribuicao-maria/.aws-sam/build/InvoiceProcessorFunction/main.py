# -*- coding: utf-8 -*-
import json
import base64
import logging
from multipart_utils import parse_multipart
from s3_utils import upload_file, BUCKET_NAME
from textract_process import extractData
from llm_process import refinementGemini


logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    
    logger.info("Iniciando processamento de nota fiscal")
    
    try:
        
        body_bytes = base64.b64decode(event["body"])
        headers = event.get("headers", {})
        content_type = headers.get("Content-Type")
        
        logger.info(f"Processando arquivo - Content-Type: {content_type}")

        
        file = parse_multipart(body_bytes, content_type)
        
        if not file:
            logger.error("Arquivo nao encontrado na requisicao")
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Nenhum arquivo encontrado"})
            }

        filename = file["filename"]
        content = file["content"]
        content_type = file["content_type"]
        
        logger.info(f"Arquivo recebido: {filename} ({len(content)} bytes)")

        
        upload_file("raw", filename, content, content_type)
        logger.info("Arquivo salvo no S3 (pasta raw)")

        
        logger.info("Extraindo texto com Textract...")
        content_nf = extractData(filename, BUCKET_NAME)
        
        
        logger.info("Processando dados com Gemini...")
        formatted_data = refinementGemini(content_nf)
        
        
        logger.info(f"DADOS EXTRAIDOS: Emissor: {formatted_data.get('nome_emissor', 'None')} | CNPJ: {formatted_data.get('CNPJ_emissor', 'None')} | Data: {formatted_data.get('data_emissao', 'None')} | NF: {formatted_data.get('numero_nota_fiscal', 'None')} | Serie: {formatted_data.get('serie_nota_fiscal', 'None')} | Valor: R$ {formatted_data.get('valor_total', 'None')} | Pagamento: {formatted_data.get('forma_pgto', 'None')}")

        
        payment_method = formatted_data.get("forma_pgto", "")
        
        if payment_method and payment_method.lower() in ["pix", "dinheiro"]:
            folder = "Dinheiro_PIX"
        else:
            folder = "Outros"

        logger.info(f"Forma de pagamento: {payment_method} - Salvando em: {folder}")

        
        upload_file(folder, filename, content, content_type)
        
        logger.info("Processamento concluido com sucesso!")

        return {
            "statusCode": 200,
            "body": json.dumps(formatted_data, ensure_ascii=False, indent=4)
        }

    except Exception as e:
        logger.error(f"Erro no processamento: {str(e)}")
        return {
            "statusCode": 500,
            "body": json.dumps({
                "error": "Erro interno no servidor",
                "details": str(e)
            }, ensure_ascii=False)
        }