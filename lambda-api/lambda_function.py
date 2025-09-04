import base64
import json
import traceback
import os
import boto3
import spacy
import requests
from typing import Any, Dict
from requests_toolbelt.multipart import decoder
from spacy.matcher import Matcher

s3_client = boto3.client("s3")
textract_client = boto3.client("textract")

nlp = spacy.load("pt_core_news_md")


def clean_extracted_data(data: Dict[str, Any]) -> Dict[str, Any]:
    for key, value in data.items():
        if isinstance(value, str):
            data[key] = value.replace("\n", " ").replace("\r", " ").strip()
            while "  " in data[key]:
                data[key] = data[key].replace("  ", " ")
        elif value is None:
            data[key] = "None"
    return data


def refine_with_llm(data: Dict[str, Any], full_text: str) -> Dict[str, Any]:
    google_api_key = os.environ.get("GOOGLE_API_KEY")
    if not google_api_key:
        print("AVISO: Chave da API do Google não encontrada.")
        return data

    prompt = f"""
    Extraia os seguintes dados de uma nota fiscal brasileira:
    - nome_emissor
    - CNPJ_emissor
    - endereco_emissor
    - CNPJ_CPF_consumidor
    - data_emissao
    - numero_nota_fiscal
    - serie_nota_fiscal
    - valor_total
    - forma_pgto (pix, dinheiro, cartao, outros)

    Responda APENAS com JSON válido. Use null se não encontrar.
    
    Texto:
    ---
    {full_text}
    ---
    """

    model_name = "gemini-1.5-flash-latest"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={google_api_key}"

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"response_mime_type": "application/json"},
    }

    try:
        response = requests.post(
            url, headers={"Content-Type": "application/json"}, json=payload, timeout=25
        )
        response.raise_for_status()

        generated_text = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(generated_text)

    except Exception as e:
        print(f"Erro no Gemini: {e}")
        return data


def structure_nf_data(text_response) -> dict[str, Any]:

    full_text = ""
    for block in text_response.get("Blocks", []):
        if block.get("BlockType") == "LINE":
            full_text += block.get("Text", "") + "\n"

    doc = nlp(full_text)
    matcher = Matcher(nlp.vocab)

    cnpj_pattern = [
        {"SHAPE": "dd"},
        {"TEXT": "."},
        {"SHAPE": "ddd"},
        {"TEXT": "."},
        {"SHAPE": "ddd"},
        {"TEXT": "/"},
        {"SHAPE": "dddd"},
        {"TEXT": "-"},
        {"SHAPE": "dd"},
    ]
    matcher.add("CNPJ", [cnpj_pattern])

    cpf_pattern = [
        {"SHAPE": "ddd"},
        {"TEXT": "."},
        {"SHAPE": "ddd"},
        {"TEXT": "."},
        {"SHAPE": "ddd"},
        {"TEXT": "-"},
        {"SHAPE": "dd"},
    ]
    matcher.add("CPF", [cpf_pattern])

    matches = matcher(doc)

    output = {
        "nome_emissor": None,
        "CNPJ_emissor": None,
        "endereco_emissor": None,
        "CNPJ_CPF_consumidor": None,
        "data_emissao": None,
        "numero_nota_fiscal": None,
        "serie_nota_fiscal": None,
        "valor_total": None,
        "forma_pgto": "outros",
    }

    for match_id, start, end in matches:
        rule_id = nlp.vocab.strings[match_id]
        span = doc[start:end]
        if rule_id == "CNPJ" and not output["CNPJ_emissor"]:
            output["CNPJ_emissor"] = span.text
        elif rule_id == "CPF":
            output["CNPJ_CPF_consumidor"] = span.text

    return output, full_text


def process_and_store_invoice(bucket_name, filename, file_content):
    temp_key = f"temp/{filename}"
    s3_client.put_object(Bucket=bucket_name, Key=temp_key, Body=file_content)

    text_response = textract_client.detect_document_text(
        Document={"S3Object": {"Bucket": bucket_name, "Name": temp_key}}
    )

    initial_data, full_text = structure_nf_data(text_response)
    final_data = refine_with_llm(initial_data, full_text)
    final_data = clean_extracted_data(final_data)

    payment_method = final_data.get("forma_pgto", "outros").lower()

    if "pix" in payment_method or "dinheiro" in payment_method:
        folder = "Dinheiro"
    elif any(
        word in payment_method
        for word in [
            "cartao",
            "cartão",
            "credito",
            "crédito",
            "debito",
            "débito",
            "card",
        ]
    ):
        folder = "Outros"
    else:
        folder = "Outros"

    final_key = f"NF/{folder}/{filename}"
    s3_client.copy_object(
        Bucket=bucket_name,
        CopySource={"Bucket": bucket_name, "Key": temp_key},
        Key=final_key,
    )
    s3_client.delete_object(Bucket=bucket_name, Key=temp_key)

    return final_data


def lambda_handler(event, context):
    BUCKET_NAME = os.environ["S3_BUCKET_NAME"]
    try:
        body_bytes = base64.b64decode(event["body"])
        headers = {k.lower(): v for k, v in event["headers"].items()}
        content_type = headers.get("content-type")

        if not content_type:
            return {
                "statusCode": 400,
                "body": json.dumps({"message": "Content-type faltante"}),
            }

        multipart_data = decoder.MultipartDecoder(body_bytes, content_type)
        filename, file_content = "unknown_file", None

        for part in multipart_data.parts:
            part_headers = {
                k.decode("utf-8", errors="ignore").lower(): v.decode(
                    "utf-8", errors="ignore"
                )
                for k, v in part.headers.items()
            }
            disposition = part_headers.get("content-disposition")
            if disposition and "filename" in disposition:
                params = dict(
                    x.strip().split("=") for x in disposition.split(";") if "=" in x
                )
                filename = params.get("filename", '"unknown_file"').strip('"').strip()
                file_content = part.content
                break

        if file_content is None:
            return {
                "statusCode": 400,
                "body": json.dumps({"message": "Arquivo não encontrado"}),
            }

        supported_formats = (".jpg", ".jpeg", ".png", ".pdf", ".tiff")
        if not filename.lower().endswith(supported_formats):
            return {
                "statusCode": 415,
                "body": json.dumps(
                    {"message": f"Formato inválido. Suportados: {supported_formats}"}
                ),
            }

        final_data = process_and_store_invoice(BUCKET_NAME, filename, file_content)
        return {"statusCode": 201, "body": json.dumps(final_data, ensure_ascii=False)}

    except Exception as e:
        print(traceback.format_exc())
        return {
            "statusCode": 500,
            "body": json.dumps(
                {"message": "Erro interno", "error": str(e)}, ensure_ascii=False
            ),
        }
