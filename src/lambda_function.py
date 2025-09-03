from receberArquivo import receber_arquivo
from textract import usar_textract, salvar
import json
import boto3
import os

S3_BUCKET = os.environ.get('S3_BUCKET', 'bucket-de-arquivos')

def lambda_handler(event, context):
    print( "[INFO] Lambda iniciada.")
    print(f"[INFO] Evento recebido: {json.dumps(event)}")
    print(f"[INFO] Bucket configurado: {S3_BUCKET}")

    try:
        imagem_key = receber_arquivo(event)
        print(f"[INFO] Arquivo salvo no S3 com key {imagem_key}")

        result_textract = usar_textract(imagem_key, S3_BUCKET)
        print(f"[INFO] Resultado do processamento NLP: {json.dumps(result_textract)}")
        
        save = salvar(imagem_key, S3_BUCKET, result_textract)

        return {
            "statusCode": 200,
            "body": json.dumps({"message": "Imagem processada", "dados": result_textract, "destino" : save}, indent=4, ensure_ascii=False)
        }

    except Exception as e:
        print(f"[ERROR] Falha na execucao da Lambda: {str(e)}")
        import traceback
        print(traceback.print_exc())
        
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }