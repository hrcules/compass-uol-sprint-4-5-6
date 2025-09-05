import boto3
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def salvar(file_key, bucket_name, dados_extraidos):
    logger.info(f"[INFO] Iniciando salvamento do arquivo: {file_key}")
    logger.info(f"[DEBUG] Dados extraídos recebidos: {dados_extraidos}")
                
    s3 = boto3.client("s3")

    imagem = file_key.split("/")[-1]

    destino = ""
    

    if dados_extraidos["forma_pgto"] == "dinheiro/pix":
        destino = f"dinheiro-pix/{imagem}"
    else:
        destino = f"outros/{imagem}"

    logger.info(f"[INFO] Caminho de destino definido: {destino}")

    s3.copy_object(
        Bucket = f"{bucket_name}",
        CopySource = {"Bucket" : f"{bucket_name}","Key" : f"{file_key}"},
        Key = destino
    )

    logger.info(f"[INFO] Arquivo copiado com sucesso para: {destino}")

    return destino