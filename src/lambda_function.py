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
        try:
            imagem_key = receber_arquivo(event)
            print(f"[INFO] Arquivo salvo no S3 com key {imagem_key}")
        except (ValueError, KeyError) as e:
            print(f"[ERROR] Falha no upload: {str(e)}")
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Arquivo inválido ou não encontrado no upload"})
            }
        except Exception as e:
            print(f"[ERROR] Erro inesperado no upload: {str(e)}")
            return {
                "body": json.dumps({"error": "Arquivo inválido ou não encontrado no upload"})
            }

        try:
            result_textract, texto = usar_textract(imagem_key, S3_BUCKET)
            print(f"[INFO] Resultado do processamento NLP: {json.dumps(result_textract)}")
        except boto3.exceptions.Boto3Error as e:
            print(f"[ERROR] Falha no AWS Textract: {str(e)}")
            return {
                "statusCode": 500,
                "body": json.dumps({"error": "Falha no serviço de extração de texto"})
            }
        except Exception as e:
            print(f"[ERROR] Falha no processamento Textract: {str(e)}")
            return {
                "statusCode": 500,
                "body": json.dumps({"error": "Falha no serviço de extração de texto"})
            }
        
        try:
            resultado_final = uso_gemini(GOOGLE_API_KEY, result_textract, texto)
        except (ValueError) as e:
            print(f"[ERROR] Resposta do gemini invalida: {str(e)}")
            return {
                "statusCode": 500,
                "body": json.dumps({"error": "Falha no tratamento com o Gemini"})
            }
        except Exception as e:
            print(f"[ERROR] Falha no Gemini: {str(e)}")
            return {
                "statusCode": 500,
                "body": json.dumps({"error": "Falha no tratamento com Gemini"})
            }
        
        try:
            save = salvar(imagem_key, S3_BUCKET, result_textract)
        except boto3.exceptions.Boto3Error as e:
            print(f"[ERROR] Erro ao salvar imagem no S3: {str(e)}")
        except Exception as e:
            print(f"[ERROR] Erro na organização do arquivo: {str(e)}")
        return {
            "statusCode": 200,
            "body": json.dumps({"status": "Success"}, resultado_final, indent=4, ensure_ascii=False)
        }

    except Exception as e:
        print(f"[ERROR] Falha na execucao da Lambda: {str(e)}")
        import traceback
        print(traceback.print_exc())
        
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }