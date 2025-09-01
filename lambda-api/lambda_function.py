import base64
import json
import traceback
import os
from typing import Any, Dict

import boto3
import spacy
from requests_toolbelt.multipart import decoder
import requests
from spacy.matcher import Matcher

s3_client = boto3.client("s3")
textract_client = boto3.client("textract")
# bedrock_runtime_client = boto3.client("bedrock-runtime")

nlp = spacy.load("pt_core_news_md")


def refine_with_llm(data: Dict[str, Any], full_text: str) -> Dict[str, Any]:
    # Código que está dando erro com o bedrock com o claude 3 sonnet
    # prompt = "Olá, LLM! Me diga se você está funcionando respondendo apenas com a frase: 'LLM ativo e respondendo'."

    # body = json.dumps({
    #     "anthropic_version": "bedrock-2023-05-31",
    #     "max_tokens": 100,
    #     "messages": [{
    #         "role": "user",
    #         "content": [{"type": "text", "text": prompt}]
    #     }]
    # })

    # try:
    #     response = bedrock_runtime_client.invoke_model(
    #         body=body,
    #         modelId="anthropic.claude-3-sonnet-20240229-v1:0",
    #         accept="application/json",
    #         contentType="application/json"
    #     )

    #     response_body = json.loads(response.get("body").read())
    #     llm_response_text = response_body.get("content")[0].get("text")

    #     print("Resposta da LLM:")
    #     print(llm_response_text)
    #     return {"mensagem": llm_response_text}

    # except Exception as e:
    #     print(f"Erro ao testar a LLM: {str(e)}")
    #     return {"mensagem": f"Erro ao chamar LLM: {str(e)}"}

    # Utilizando a Gemini como LLM
    google_api_key = os.environ.get("GOOGLE_API_KEY")
    if not google_api_key:
        print("AVISO: Chave da API do Google (GOOGLE_API_KEY) não encontrada. A pular o refinamento com LLM.")
        return data

    missing_fields = [key for key, value in data.items() if value is None]
    if not missing_fields:
        print("Nenhum campo em falta. A pular o refinamento com LLM.")
        return data

    print(f"Campos em falta, a acionar o Google Gemini para: {missing_fields}")

    prompt = f"""
    A partir do texto de uma nota fiscal brasileira, extraia os valores APENAS para os seguintes campos: {', '.join(missing_fields)}.
    A sua resposta DEVE ser apenas um objeto JSON, sem nenhum texto adicional antes ou depois. Use as chaves exatas fornecidas. Se não encontrar um valor, use null.
    Texto:
    ---
    {full_text}
    ---
    """
    
    model_name = "gemini-1.5-flash-latest"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={google_api_key}"
    
    headers = {
        "Content-Type": "application/json"
    }

    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "response_mime_type": "application/json",
        }
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=25)
        response.raise_for_status()

        response_data = response.json()
        
        generated_text = response_data['candidates'][0]['content']['parts'][0]['text']
        llm_data = json.loads(generated_text)

        print(f"Google Gemini retornou os seguintes dados: {llm_data}")

        for key, value in llm_data.items():
            if key in data and data[key] is None and value is not None:
                print(f"A atualizar o campo '{key}' com o valor do Gemini: '{value}'")
                data[key] = value

    except requests.exceptions.RequestException as e:
        print(f"ERRO ao chamar a API do Gemini: {str(e)}")

        if 'response' in locals() and response.text:
            print(f"Resposta recebida do servidor: {response.text}")
    except (KeyError, json.JSONDecodeError) as e:
        print(f"ERRO ao processar a resposta do Gemini: {str(e)}")

    return data


def structure_nf_data(textract_response, text_response) -> dict[str, Any]:
    summary_fields = {}
    for expense_doc in textract_response.get("ExpenseDocuments", []):
        for summary_field in expense_doc.get("SummaryFields", []):
            field_type = summary_field.get("Type", {}).get("Text")
            field_value = summary_field.get("ValueDetection", {}).get("Text")
            if field_type and field_value:
                summary_fields[field_type] = field_value

    full_text = ""
    for block in text_response.get("Blocks", []):
        if block.get("BlockType") == "LINE":
            full_text += block.get("Text", "") + "\n"
    doc = nlp(full_text)

    matcher = Matcher(nlp.vocab)

    cnpj_pattern = [{"SHAPE": "dd"}, {"TEXT": "."}, {"SHAPE": "ddd"}, {"TEXT": "."}, {"SHAPE": "ddd"}, {"TEXT": "/"}, {"SHAPE": "dddd"}, {"TEXT": "-"}, {"SHAPE": "dd"}]
    matcher.add("CNPJ", [cnpj_pattern])
    cpf_pattern = [{"SHAPE": "ddd"}, {"TEXT": "."}, {"SHAPE": "ddd"}, {"TEXT": "."}, {"SHAPE": "ddd"}, {"TEXT": "-"}, {"SHAPE": "dd"}]
    matcher.add("CPF", [cpf_pattern])
    serie_pattern = [{"LOWER": "série"}, {"IS_DIGIT": True}]
    matcher.add("SERIE", [serie_pattern])
    matches = matcher(doc)

    output = {
        "nome_emissor": summary_fields.get("VENDOR_NAME"), "CNPJ_emissor": None,
        "endereco_emissor": summary_fields.get("VENDOR_ADDRESS"), "CNPJ_CPF_consumidor": None,
        "data_emissao": summary_fields.get("INVOICE_RECEIPT_DATE"), "numero_nota_fiscal": summary_fields.get("INVOICE_RECEIPT_ID"),
        "serie_nota_fiscal": None, "valor_total": None, "forma_pgto": "outros",
    }

    for match_id, start, end in matches:
        rule_id = nlp.vocab.strings[match_id]
        span = doc[start:end]
        if rule_id == "CNPJ": output["CNPJ_emissor"] = span.text
        elif rule_id == "CPF": output["CNPJ_CPF_consumidor"] = span.text
        elif rule_id == "SERIE": output["serie_nota_fiscal"] = span[1].text

    total_value = summary_fields.get("TOTAL")
    if total_value:
        cleaned_value = "".join(char for char in total_value if char.isdigit() or char == ",")
        output["valor_total"] = cleaned_value.replace(",", ".")

    full_text_lower = full_text.lower()
    if "pix" in full_text_lower: output["forma_pgto"] = "pix"
    elif any(word in full_text_lower for word in ["dinheiro", "especie", "espécie"]): output["forma_pgto"] = "dinheiro"
    elif any(word in full_text_lower for word in ["cartao", "cartão", "debito", "débito", "credito", "crédito"]): output["forma_pgto"] = "cartao"

    return output, full_text


def process_and_store_invoice(bucket_name, filename, file_content):
    temp_key = f"temp/{filename}"
    s3_client.put_object(Bucket=bucket_name, Key=temp_key, Body=file_content)

    expense_response = textract_client.analyze_expense(Document={"S3Object": {"Bucket": bucket_name, "Name": temp_key}})
    text_response = textract_client.detect_document_text(Document={"S3Object": {"Bucket": bucket_name, "Name": temp_key}})

    initial_data, full_text = structure_nf_data(expense_response, text_response)

    final_data = refine_with_llm(initial_data, full_text)

    payment_method = final_data.get("forma_pgto", "outros")
    folder = "Dinheiro" if payment_method in ["dinheiro", "pix"] else "Outros"

    final_key = f"NF/{folder}/{filename}"
    s3_client.copy_object(Bucket=bucket_name, CopySource={"Bucket": bucket_name, "Key": temp_key}, Key=final_key)
    s3_client.delete_object(Bucket=bucket_name, Key=temp_key)

    return final_data


def lambda_handler(event, context):
    BUCKET_NAME = os.environ["S3_BUCKET_NAME"]
    try:
        body_bytes = base64.b64decode(event["body"])
        headers = {k.lower(): v for k, v in event["headers"].items()}
        content_type = headers.get("content-type")

        if not content_type:
            return {"statusCode": 400, "body": json.dumps({"message": "'content-type' faltante."})}

        multipart_data = decoder.MultipartDecoder(body_bytes, content_type)
        filename, file_content = "unknown_file", None

        for part in multipart_data.parts:
            part_headers = {k.decode("utf-8", errors="ignore").lower(): v.decode("utf-8", errors="ignore") for k, v in part.headers.items()}
            disposition = part_headers.get("content-disposition")
            if disposition and "filename" in disposition:
                params = dict(x.strip().split("=") for x in disposition.split(";") if "=" in x)
                filename = params.get("filename", '"unknown_file"').strip('"').strip()
                file_content = part.content
                break

        if file_content is None:
            return {"statusCode": 400, "body": json.dumps({"message": "Nenhum arquivo encontrado no form."})}

        supported_formats = (".jpg", ".jpeg", ".png", ".pdf", ".tiff")
        if not filename.lower().endswith(supported_formats):
            return {"statusCode": 415, "body": json.dumps({"message": f"Formato de arquivo inválido. Suportados: {supported_formats}"})}

        final_data = process_and_store_invoice(BUCKET_NAME, filename, file_content)

        return {"statusCode": 201, "body": json.dumps(final_data, ensure_ascii=False)}

    except Exception as e:
        print(traceback.format_exc())
        return {"statusCode": 500, "body": json.dumps({"message": "Erro interno ao processar a request.", "error": str(e)}, ensure_ascii=False)}
