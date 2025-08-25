import boto3
import json
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

textract = boto3.client('textract', region_name="us-east-1")

def usar_textract(file_key, bucket_name):

    dados_extraidos = {}
    
    logger.info(f"Processando arquivo: {file_key}")
    expense_response = textract.analyze_expense(
            Document={"S3Object": {"Bucket": bucket_name, "Name": file_key}}
        )
    
    if expense_response:
        logger.info(f"Arquivo processado com sucesso: {file_key}")

    montar_campos_expense(expense_response, dados_extraidos)

    return dados_extraidos

def montar_campos_expense(expense_response, fields):

    for doc in expense_response["ExpenseDocuments"]:
        for field in doc["SummaryFields"]:
            key = field.get("Type", {}).get("Text", "")
            value = field.get("ValueDetection", {}).get("Text", "")
            
            if key and value:
                fields[key] = value