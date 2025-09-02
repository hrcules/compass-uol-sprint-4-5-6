from receberArquivo import receber_arquivo
from textract import usar_textract, salvar
import json
import boto3
import os

S3_BUCKET = os.environ.get('S3_BUCKET', 'bucket-de-arquivos')

def lambda_handler(event, context):
    try:
        imagem_key = receber_arquivo(event)

        result_textract = usar_textract(imagem_key, S3_BUCKET)
        
        save = salvar(imagem_key, S3_BUCKET, result_textract)

        return {
            "statusCode": 200,
            "body": json.dumps({"message": "Imagem processada", "dados": result_textract, "destino" : save}, indent=4, ensure_ascii=False)
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }