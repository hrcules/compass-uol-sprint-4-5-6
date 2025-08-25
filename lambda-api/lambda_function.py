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


def structure_nf_data(textract_response) -> dict[str, Any]:
    summary_fields = {}
    for expense_doc in textract_response.get("ExpenseDocuments", []):
        for summary_field in expense_doc.get("SummaryFields", []):
            field_type = summary_field.get("Type", {}).get("Text")
            field_value = summary_field.get("ValueDetection", {}).get("Text")
            if field_type and field_value:
                summary_fields[field_type] = field_value

    full_text = ""
    for block in textract_response.get("Blocks", []):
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

    for token in doc:
        if token.lower_ in ["dinheiro"]:
            output["forma_pgto"] = "dinheiro"
            break
        if token.lower_ in ["pix"]:
            output["forma_pgto"] = "pix"
            break
        if token.lower_ in ["cartao", "cartão"]:
            output["forma_pgto"] = "cartao"
            break

    return output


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

        object_key = f"NF/{filename}"
        s3_client.put_object(Bucket=BUCKET_NAME, Key=object_key, Body=file_content)

        response = textract_client.analyze_expense(
            Document={"S3Object": {"Bucket": BUCKET_NAME, "Name": object_key}}
        )

        final_data = structure_nf_data(response)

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
