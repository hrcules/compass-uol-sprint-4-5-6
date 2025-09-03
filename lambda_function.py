import json
import os

from app.services import textract_service as textract
from app.processors import nlp_processor
from app import file_decoder

BUCKET_NAME = os.environ["BUCKET_NAME"]


def lambda_handler(event, context):

    try:
        if not event.get("isBase64Encoded"):
            return {"statusCode": 400, "body": "Esperado body base64"}

        fileData = file_decoder.getFileData(event)

        textractResponse = textract.analyzeImageBytes(fileData["Content"])
        print(f"Textract response: \n{textractResponse}")

        data = nlp_processor.analyzeJson(textractResponse)
        print(f"Dados obtidos: \n{data}")

        jsonData = nlp_processor.toJson(data)
        print(f"Dados formatados: \n{jsonData}")

        nlp_processor.printData(jsonData)

        return {"statusCode": 200, "body": json.dumps(jsonData)}

    except Exception as e:
        print(f"Erro: \n{e}")
        return {
            "statusCode": 500,
            "body": json.dumps({"message": str(e) or "Erro interno do servidor"}),
        }
