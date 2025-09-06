import json
import base64
from multipart_utils import parse_multipart
from s3_utils import upload_file, BUCKET_NAME
from textract_process import extractData
from llm_process import refinementGemini

def lambda_handler(event, context):

    body_bytes = base64.b64decode(event["body"])
    headers = event.get("headers", {})
    content_type = headers.get("Content-Type")

    file = parse_multipart(body_bytes, content_type)
    filename = file["filename"]
    content = file["content"]
    content_type = file["content_type"]

    if not file:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Nenhum arquivo encontrado"})
        }

    upload_file("raw", filename, content, content_type)
    content_nf = extractData(filename, BUCKET_NAME)
    formatted_data = refinementGemini(content_nf)

    payment_method = formatted_data.get("forma_pgto")

    if payment_method.lower() in ["pix", "dinheiro"]:
        folder = "Dinheiro_PIX"
    else:
        folder = "Outros"

    upload_file(folder, filename, content, content_type)

    return {
        "statusCode": 200,
        "body": json.dumps(formatted_data, ensure_ascii=False, indent=4)
    }