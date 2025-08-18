import boto3
import json
import base64
import uuid
import os
import re
import traceback
from datetime import datetime

# Inicializa clientes AWS
REGION = os.environ.get('REGION', 'us-east-1')
BUCKET_NAME = os.environ['BUCKET_NAME']
s3 = boto3.client('s3', region_name=REGION)
textract = boto3.client('textract', region_name=REGION)

def lambda_handler(event, context):
    try:
        log("Recebendo imagem...")
        body = event.get("body", "")
        is_base64 = event.get("isBase64Encoded", False)

        if not is_base64:
            return error_response("Arquivo não está codificado em base64.")

        image_bytes = base64.b64decode(body)
        file_name = f"nota_{uuid.uuid4().hex}.jpg"
        raw_key = f"raw/{file_name}"

        # Upload da imagem
        upload_to_s3(raw_key, image_bytes)

        # Extração com Textract
        log("Executando Textract...")
        response = textract.detect_document_text(
            Document={'S3Object': {'Bucket': BUCKET_NAME, 'Name': raw_key}}
        )
        texto = " ".join([item["Text"] for item in response["Blocks"] if item["BlockType"] == "LINE"])
        log(f"Texto extraído: {texto[:100]}...")

        # NLP simplificado
        dados = extrair_dados(texto)

        # Salva JSON
        timestamp = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
        json_key = f"textract/{timestamp}_{file_name.replace('.jpg', '.json')}"
        upload_to_s3(json_key, json.dumps(dados), content_type='application/json')

        # Move imagem para pasta classificada
        forma_pgto = dados.get("forma_pgto", "outros")
        destino_key = f"classified/{forma_pgto}/{file_name}"
        mover_arquivo(raw_key, destino_key)

        return {
            "statusCode": 200,
            "body": json.dumps(dados)
        }

    except Exception as e:
        log("Erro durante execução:")
        log(traceback.format_exc())
        return error_response(str(e))

# Funções auxiliares

def log(msg):
    print(f"[LOG] {msg}")

def error_response(msg):
    return {"statusCode": 500, "body": json.dumps({"erro": msg})}

def upload_to_s3(key, body, content_type='image/jpeg'):
    response = s3.put_object(Bucket=BUCKET_NAME, Key=key, Body=body, ContentType=content_type)
    if response['ResponseMetadata']['HTTPStatusCode'] != 200:
        raise Exception(f"Falha ao salvar {key} no S3")
    log(f"Arquivo salvo: {key}")

def mover_arquivo(origem, destino):
    s3.copy_object(Bucket=BUCKET_NAME, CopySource={'Bucket': BUCKET_NAME, 'Key': origem}, Key=destino)
    s3.delete_object(Bucket=BUCKET_NAME, Key=origem)
    log(f"Imagem movida para: {destino}")

def extrair_dados(texto):
    return {
        "nome_emissor": extrair_nome(texto),
        "CNPJ_emissor": extrair_cnpj(texto),
        "endereco_emissor": extrair_endereco(texto),
        "CNPJ_CPF_consumidor": extrair_cpf(texto),
        "data_emissao": extrair_data(texto),
        "numero_nota_fiscal": extrair_numero_nota(texto),
        "serie_nota_fiscal": extrair_serie(texto),
        "valor_total": extrair_valor(texto),
        "forma_pgto": extrair_pagamento(texto)
    }

# Regex simplificado
def extrair_cnpj(texto):
    match = re.search(r'\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}', texto)
    return match.group(0) if match else None

def extrair_cpf(texto):
    match = re.search(r'\d{3}\.\d{3}\.\d{3}-\d{2}', texto)
    return match.group(0) if match else None

def extrair_data(texto):
    match = re.search(r'\d{2}/\d{2}/\d{4}', texto)
    return match.group(0) if match else None

def extrair_valor(texto):
    match = re.search(r'R?\$?\s?\d+,\d{2}', texto)
    return match.group(0).replace("R$", "").strip() if match else None

def extrair_pagamento(texto):
    if "dinheiro" in texto.lower() or "pix" in texto.lower():
        return "dinheiro"
    return "outros"

def extrair_nome(texto):
    return None  # Placeholder

def extrair_endereco(texto):
    return None  # Placeholder

def extrair_numero_nota(texto):
    match = re.search(r'Nota Fiscal\s*No\.?\s*(\d+)', texto)
    return match.group(1) if match and match.group(1) else None

def extrair_serie(texto):
    match = re.search(r'Série\s*(\d+)', texto)
    return match.group(1) if match and match.group(1) else None