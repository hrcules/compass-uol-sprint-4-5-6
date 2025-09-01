import json
import base64
import os
import boto3
import email
import urllib.request
import traceback
 
# Variáveis de ambiente
BucketName = os.environ.get("BUCKET_NAME")
gemini_api_key = os.environ.get("GEMINI_API_KEY")
 
# Clientes AWS
S3Client = boto3.client("s3")
TextractClient = boto3.client("textract")
 
def ExtractTextFromDocument(file_bytes: bytes) -> list:
    """Extrai linhas de texto usando AWS Textract."""
    response = TextractClient.detect_document_text(Document={"Bytes": file_bytes})
    return [
        block["Text"]
        for block in response.get("Blocks", [])
        if block["BlockType"] == "LINE"
    ]
 
def extrair_dados(extrair_texto: str) -> dict:
    """Envia texto para API Gemini e retorna dados estruturados."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={gemini_api_key}"
    prompt = f"""
    Analise o texto de uma nota fiscal e retorne um objeto JSON com os campos:
    "nome_emissor": "<nome-fornecedor>",
    "CNPJ_emissor": "00.000.000/0000-00",
    "endereco_emissor": "<endereco-fornecedor>",
    "CNPJ_CPF_consumidor": "000.000.000-00",
    "data_emissao": "00/00/0000",
    "numero_nota_fiscal": "123456",
    "serie_nota_fiscal": "123",
    "valor_total": "0000.00",
    "forma_pgto": "<dinheiro/pix/outros>"
 
    Importante: para campos não identificados, colocar None.
    Texto da nota fiscal:
    ---
    {extrair_texto}
    ---
    """
 
    data = {
        "contents": [{
            "parts": [{
                "text": prompt
            }]
        }]
    }
 
    json_data = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=json_data, headers={'Content-Type': 'application/json'})
 
    try:
        with urllib.request.urlopen(req) as response:
            response_body = json.loads(response.read())
            json_response_text = response_body["candidates"][0]["content"]["parts"][0]["text"]
 
            # Remove marcação de bloco de código, se existir
            if json_response_text.strip().startswith("```json"):
                json_response_text = json_response_text.strip()[7:-3]
 
            return json.loads(json_response_text)
 
    except Exception as e:
        print(f"Erro ao chamar a API Gemini: {e}")
        if hasattr(e, "read"):
            print(f"Detalhe do erro: {e.read().decode()}")
        return {"erro": "Falha ao processar com Gemini"}
 
def mover_para_pasta_pagamento(bucket, key, forma_pgto):
    """Move o arquivo para a pasta correta no S3 com base na forma de pagamento."""
    forma_pgto_normalizada = (forma_pgto or "").strip().lower()
 
    if forma_pgto_normalizada == "dinheiro":
        pasta_destino = "dinheiro/"
    elif forma_pgto_normalizada == "pix":
        pasta_destino = "pix/"
    else:
        pasta_destino = "outros/"
 
    novo_key = f"{pasta_destino}{os.path.basename(key)}"
 
    # Copia para nova pasta
    S3Client.copy_object(
        Bucket=bucket,
        CopySource={'Bucket': bucket, 'Key': key},
        Key=novo_key
    )
 
    # Remove original
    S3Client.delete_object(Bucket=bucket, Key=key)
 
    print(f"Arquivo movido para {novo_key}")
    return novo_key
 
def lambda_handler(event, context):
    try:
        headers = event.get("headers") or event.get("params", {}).get("header", {})
        content_type = next(
            (headers[key] for key in headers if key.lower() == "content-type"),
            None,
        )
        if not content_type:
            raise ValueError("Header 'Content-Type' não encontrado.")
 
        body_decodificado = base64.b64decode(event["body"])
        msg = email.message_from_bytes(
            b"Content-Type: " + content_type.encode() + b"\r\n" + body_decodificado
        )
 
        payload = msg.get_payload()
        if not isinstance(payload, list):
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Formato de mensagem inválido ou sem anexos."})
            }
 
        for part in payload:
            if part.get_filename():
                file_content = part.get_payload(decode=True)
 
                # Salva no S3 (pasta raiz temporária)
                original_key = part.get_filename()
                S3Client.put_object(Bucket=BucketName, Key=original_key, Body=file_content)
 
                # Extrai texto
                extracted_lines = ExtractTextFromDocument(file_content)
 
                # Extrai dados estruturados
                dados_nf = extrair_dados("\n".join(extracted_lines))
 
                # Move para pasta correta no S3
                if "forma_pgto" in dados_nf:
                    novo_key = mover_para_pasta_pagamento(BucketName, original_key, dados_nf["forma_pgto"])
                    dados_nf["arquivo_s3"] = novo_key
 
                # Retorna dados
                return {
                    "statusCode": 200,
                    "body": json.dumps(dados_nf, ensure_ascii=False)
                }
 
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Nenhum arquivo encontrado no multipart."})
        }
 
    except TextractClient.exceptions.UnsupportedDocumentException:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Formato de documento não suportado pelo Textract (use JPG, PNG ou PDF)."})
        }
 
    except Exception as e:
        print(traceback.format_exc())
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }