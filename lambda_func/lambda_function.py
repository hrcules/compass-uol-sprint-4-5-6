import json
import base64
import os
import boto3
import email
import urllib.request
import traceback

BucketName = os.environ.get("BUCKET_NAME")
gemini_api_key = os.environ.get("GEMINI_API_KEY")

S3Client = boto3.client("s3")
TextractClient = boto3.client("textract")

def ExtractTextFromDocument(file_bytes: bytes) -> list:
    response = TextractClient.detect_document_text(Document={"Bytes": file_bytes})
    return [
        block["Text"]
        for block in response.get("Blocks", [])
        if block["BlockType"] == "LINE"
    ]

def extrair_dados(extrair_texto: str) -> dict:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={gemini_api_key}"

    prompt = f"""
    Você é um extrator de dados de notas fiscais.
    Analise o texto e retorne um JSON com os campos:
    "nome_emissor", "CNPJ_emissor", "endereco_emissor",
    "CNPJ_CPF_consumidor", "data_emissao", "numero_nota_fiscal",
    "serie_nota_fiscal", "valor_total", "forma_pgto".
    
    Para campos não identificados, use null.
    
    Exemplo 1:
    Texto:
    Fornecedor: Supermercado ABC Ltda
    CNPJ: 12.345.678/0001-99
    Endereço: Rua das Flores, 123, Centro, São Paulo, SP
    Data: 01/09/2025
    Número: 12345 Série: 1
    Valor total: 250.00
    Forma de pagamento: PIX
    
    Saída:
    {{
    "nome_emissor": "Supermercado ABC Ltda",
    "CNPJ_emissor": "12.345.678/0001-99",
    "endereco_emissor": "Rua das Flores, 123, Centro, São Paulo, SP",
    "CNPJ_CPF_consumidor": null,
    "data_emissao": "01/09/2025",
    "numero_nota_fiscal": "12345",
    "serie_nota_fiscal": "1",
    "valor_total": "250.00",
    "forma_pgto": "pix"
    }}
    
    Exemplo 2:
    Texto:
    Fornecedor: Padaria Pão Quente
    CNPJ: 98.765.432/0001-11
    Endereço: Av. Brasil, 500, Centro, Rio de Janeiro, RJ
    Data: 15/08/2025
    Número: 9876 Série: 2
    Valor total: 50.00
    Forma de pagamento: Dinheiro
    
    Saída:
    {{
    "nome_emissor": "Padaria Pão Quente",
    "CNPJ_emissor": "98.765.432/0001-11",
    "endereco_emissor": "Av. Brasil, 500, Centro, Rio de Janeiro, RJ",
    "CNPJ_CPF_consumidor": null,
    "data_emissao": "15/08/2025",
    "numero_nota_fiscal": "9876",
    "serie_nota_fiscal": "2",
    "valor_total": "50.00",
    "forma_pgto": "dinheiro"
    }}
    
    Exemplo 3:
    Texto:
    Fornecedor: Loja de Eletrônicos XPTO
    CNPJ: 11.222.333/0001-44
    Endereço: Rua das Palmeiras, 45, Centro, Belo Horizonte, MG
    CPF do consumidor: 123.456.789-00
    Data: 20/07/2025
    Número: 555 Série: 5
    Valor total: 1999.90
    Forma de pagamento: Cartão de Crédito
    
    Saída:
    {{
    "nome_emissor": "Loja de Eletrônicos XPTO",
    "CNPJ_emissor": "11.222.333/0001-44",
    "endereco_emissor": "Rua das Palmeiras, 45, Centro, Belo Horizonte, MG",
    "CNPJ_CPF_consumidor": "123.456.789-00",
    "data_emissao": "20/07/2025",
    "numero_nota_fiscal": "555",
    "serie_nota_fiscal": "5",
    "valor_total": "1999.90",
    "forma_pgto": "cartão de crédito"
    }}
    
    Agora processe o seguinte texto:
    ---
    {extrair_texto}
    ---
    """

    data = {"contents": [{"parts": [{"text": prompt}]}]}
    json_data = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=json_data, headers={'Content-Type': 'application/json'})

    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            response_body = json.loads(response.read())
            json_response_text = response_body["candidates"][0]["content"]["parts"][0]["text"]

            if json_response_text.strip().startswith("```json"):
                json_response_text = json_response_text.strip()[7:-3]

            return json.loads(json_response_text)

    except Exception as e:
        print(f"Erro ao chamar a API Gemini: {e}")
        if hasattr(e, "read"):
            print(f"Detalhe do erro: {e.read().decode()}")
        return {"erro": "Falha ao processar com Gemini"}

def mover_para_pasta_pagamento(bucket, key, forma_pgto):
    forma_pgto_normalizada = (forma_pgto or "").strip().lower()

    if forma_pgto_normalizada in ("dinheiro", "pix"):
        pasta_destino = "dinheiro/"
    else:
        pasta_destino = "outros/"

    novo_key = f"{pasta_destino}{os.path.basename(key)}"

    S3Client.copy_object(
        Bucket=bucket,
        CopySource={'Bucket': bucket, 'Key': key},
        Key=novo_key
    )
    S3Client.delete_object(Bucket=bucket, Key=key)

    print(f"Arquivo movido para {novo_key}")
    return novo_key

def substituir_none_por_string(dados: dict) -> dict:
    return {k: ("None" if v is None else v) for k, v in dados.items()}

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

                original_key = part.get_filename()
                S3Client.put_object(Bucket=BucketName, Key=original_key, Body=file_content)

                extracted_lines = ExtractTextFromDocument(file_content)

                dados_nf = extrair_dados("\n".join(extracted_lines))

                if "forma_pgto" not in dados_nf or not dados_nf["forma_pgto"]:
                    return {
                        "statusCode": 400,
                        "body": json.dumps({
                            "error": "Forma de pagamento não identificada. Arquivo não movido.",
                            "dados_extraidos": substituir_none_por_string(dados_nf)
                        }, ensure_ascii=False)
                    }

                novo_key = mover_para_pasta_pagamento(BucketName, original_key, dados_nf["forma_pgto"])
                dados_nf["arquivo_s3"] = novo_key

                dados_nf.pop("arquivo_s3", None)

                return {
                    "statusCode": 200,
                    "body": json.dumps(substituir_none_por_string(dados_nf), ensure_ascii=False)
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