from receberArquivo import receber_arquivo
from textract import usar_textract
from orgS3 import salvar
from llmGemini import uso_gemini
import json
import boto3
import os

S3_BUCKET = os.environ.get('S3_BUCKET', 'bucket-de-arquivos')
GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY', '<YOUR_GoogleAPIKey_HERE>')

def lambda_handler(event, context):
    print( "[INFO] Lambda iniciada.")
    print(f"[INFO] Evento recebido: {json.dumps(event)}")
    print(f"[INFO] Bucket configurado: {S3_BUCKET}")

    try:
        imagem_key = receber_arquivo(event)
        print(f"[INFO] Arquivo salvo no S3 com key {imagem_key}")

        result_textract, texto = usar_textract(imagem_key, S3_BUCKET)
        print(f"[INFO] Resultado do processamento NLP: {json.dumps(result_textract)}")
        
        resultado_final = uso_gemini(GOOGLE_API_KEY, result_textract, texto)

        save = salvar(imagem_key, S3_BUCKET, result_textract)

        return {
            "statusCode": 200,
            "body": json.dumps(resultado_final, indent=4, ensure_ascii=False)
        }

    except Exception as e:
        print(f"[ERROR] Falha na execucao da Lambda: {str(e)}")
        import traceback
        print(traceback.print_exc())
        
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }