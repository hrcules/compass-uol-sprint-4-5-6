import boto3
import os
from datetime import datetime

s3 = boto3.client("s3")

BUCKET_NAME = os.environ["BUCKET_NAME"]  

def move_invoice_by_payment(file_key, extracted_data):
    
    # Pega o método de pagamento
    payment_method = (extracted_data.get("forma_pgto") or "").lower()
    
    # Cria timestamp para gerar nome único do arquivo
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")

    # Cria um nome único com timestamp a partir do nome do arquivo original
    original_name = file_key.split("/")[-1]  
    new_name = f"{original_name.split('.')[0]}_{timestamp}.{original_name.split('.')[-1]}"
    
    # Define o prefixo de destino baseado no método de pagamento
    if payment_method in ["dinheiro", "pix"]:
        destination = f"dinheiro/{new_name}"
    else:
        destination = f"outros/{new_name}"
    
    # Copia o arquivo para o novo prefixo dentro do mesmo bucket
    s3.copy_object(
        Bucket=BUCKET_NAME,
        CopySource={"Bucket": BUCKET_NAME, "Key": file_key},
        Key=destination
    )
    