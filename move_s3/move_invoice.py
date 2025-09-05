import os
from datetime import datetime
import boto3
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3 = boto3.client("s3")

BUCKET_NAME = os.environ["BUCKET_NAME"]

def move_invoice_by_payment(file_key, extracted_data):

    # Pega o método de pagamento
    payment_method = extracted_data.get("forma_pgto")
    
    # Verifica se o campo está vazio ou None
    if not payment_method:
        error_message = "Houve um problema na leitura da nota. Não foi possível mover o arquivo."
        logger.error(f"{error_message} Arquivo: {file_key}")
        return {"status": 400, "message": error_message}
    
    payment_method = payment_method.lower()
    
    # Cria timestamp para gerar nome único do arquivo
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")

    # Extrai o nome do arquivo, separa base e extensão, e gera o novo nome com timestamp
    original_name = file_key.rsplit("/", 1)[-1]
    base, ext = os.path.splitext(original_name)
    new_name = f"{base}_{timestamp}{ext}"
    
    # Define o prefixo de destino baseado no método de pagamento
    if payment_method in ["dinheiro", "pix"]:
        destination = f"dinheiro/{new_name}"
    else:
        destination = f"outros/{new_name}"
    
    # Garante que também exista uma cópia no diretório "original/"
    original_destination = f"original/{new_name}"  
    
    try:
        # Copia para a pasta de pagamento
        s3.copy_object(
            Bucket=BUCKET_NAME,
            CopySource={"Bucket": BUCKET_NAME, "Key": file_key},
            Key=destination
        )
        # Copia para a pasta original
        s3.copy_object(
            Bucket=BUCKET_NAME,
            CopySource={"Bucket": BUCKET_NAME, "Key": file_key},
            Key=original_destination
        )
    except Exception as error:
        error_message = "Falha ao mover o arquivo."
        logger.error(f"{error_message} Arquivo: {file_key}. Detalhe: {error}")
        return {"status": 500, "message": error_message}
    
    # Apaga o arquivo original após cópias bem-sucedidas
    try:
        s3.delete_object(Bucket=BUCKET_NAME, Key=file_key)
    except Exception as error:
        logger.warning(f"Não foi possível deletar o arquivo original '{file_key}'. Detalhe: {error}")
     
    logger.info(f"Arquivo '{file_key}' movido com sucesso para '{destination}' e salvo original em '{original_destination}'")
    
    # Retorna apenas os dados extraídos em caso de sucesso
    return extracted_data
