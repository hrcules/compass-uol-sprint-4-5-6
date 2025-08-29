import base64
import json
import traceback
import os
from typing import Any

import boto3
import spacy
from requests_toolbelt.multipart import decoder
from spacy.matcher import Matcher

s3_client = boto3.client("s3")
textract_client = boto3.client("textract")

nlp = spacy.load("pt_core_news_md")


def structure_nf_data(textract_response, text_response) -> dict[str, Any]:
    summary_fields = {}
    for expense_doc in textract_response.get("ExpenseDocuments", []):
        for summary_field in expense_doc.get("SummaryFields", []):
            field_type = summary_field.get("Type", {}).get("Text")
            field_value = summary_field.get("ValueDetection", {}).get("Text")
            if field_type and field_value:
                cleaned_value = field_value.replace('\n', ' ').replace('\r', ' ').strip()
                summary_fields[field_type] = cleaned_value

    full_text = ""
    for block in text_response.get("Blocks", []):
        if block.get("BlockType") == "LINE":
            full_text += block.get("Text", "") + " "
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

    serie_pattern = [{"LOWER": "série"}, {"IS_DIGIT": True}]
    matcher.add("SERIE", [serie_pattern])

    matches = matcher(doc)

    output = {
        "nome_emissor": summary_fields.get("VENDOR_NAME"),
        "CNPJ_emissor": None,
        "endereco_emissor": summary_fields.get("VENDOR_ADDRESS"),
        "CNPJ_CPF_consumidor": None,
        "data_emissao": summary_fields.get("INVOICE_RECEIPT_DATE"),
        "numero_nota_fiscal": summary_fields.get("INVOICE_RECEIPT_ID"),
        "serie_nota_fiscal": None,
        "valor_total": None,
        "forma_pgto": "outros",
    }

    for match_id, start, end in matches:
        rule_id = nlp.vocab.strings[match_id]
        span = doc[start:end]
        if rule_id == "CNPJ":
            output["CNPJ_emissor"] = span.text
        elif rule_id == "CPF":
            output["CNPJ_CPF_consumidor"] = span.text
        elif rule_id == "SERIE":
            output["serie_nota_fiscal"] = span[1].text

    total_value = summary_fields.get("TOTAL")
    if total_value:
        cleaned_value = "".join(
            char for char in total_value if char.isdigit() or char == ","
        )
        output["valor_total"] = cleaned_value.replace(",", ".")

    full_text_lower = full_text.lower()
    if "pix" in full_text_lower:
        output["forma_pgto"] = "pix"
    elif any(word in full_text_lower for word in ["dinheiro", "especie", "espécie"]):
        output["forma_pgto"] = "dinheiro"
    elif any(
        word in full_text_lower
        for word in ["cartao", "cartão", "debito", "débito", "credito", "crédito"]
    ):
        output["forma_pgto"] = "cartao"

    return output


# função que processa e armazena a nota fiscal
def process_and_store_invoice(bucket_name, filename, file_content):
    temp_key = f"temp/{filename}"
    s3_client.put_object(Bucket=bucket_name, Key=temp_key, Body=file_content)

    expense_response = textract_client.analyze_expense(
        Document={"S3Object": {"Bucket": bucket_name, "Name": temp_key}}
    )

    text_response = textract_client.detect_document_text(
        Document={"S3Object": {"Bucket": bucket_name, "Name": temp_key}}
    )

    final_data = structure_nf_data(expense_response, text_response)

    payment_method = final_data.get("forma_pgto", "outros")
    if payment_method in ["dinheiro", "pix"]:
        folder = "Dinheiro"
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
                "body": json.dumps({"message": "'content-type' faltante."}),
            }

        multipart_data = decoder.MultipartDecoder(body_bytes, content_type)
        filename = "unknown_file"
        file_content = None

        for part in multipart_data.parts:
            part_headers = {
                k.decode("utf-8").lower(): v.decode("utf-8")
                for k, v in part.headers.items()
            }
            disposition = part_headers.get("content-disposition")
            if not disposition:
                continue
            if "filename" in disposition:
                params = dict(
                    x.strip().split("=") for x in disposition.split(";") if "=" in x
                )
                filename = params.get("filename", '"unknown_file"').strip('"').strip()
                file_content = part.content

        if file_content is None:
            return {
                "statusCode": 400,
                "body": json.dumps({"message": "Nenhum arquivo encontrado no form."}),
            }

        supported_formats = (".jpg", ".jpeg", ".png", ".pdf", ".tiff")
        if not filename.lower().endswith(supported_formats):
            return {
                "statusCode": 415,
                "body": json.dumps(
                    {
                        "message": f"Formato de arquivo inválido. Suportados: {supported_formats}"
                    }
                ),
            }

        final_data = process_and_store_invoice(BUCKET_NAME, filename, file_content)

        return {
            "statusCode": 201,
            "body": json.dumps(final_data, ensure_ascii=False),
        }

    except Exception as e:
        print(traceback.format_exc())
        return {
            "statusCode": 500,
            "body": json.dumps(
                {"message": "Erro interno ao processar a request.", "error": str(e)}
            ),
        }
