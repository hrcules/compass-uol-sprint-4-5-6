import json
import os

from app.services import textract_service
from app.core import nfe_extraction_pipeline, nfe_utils
from app import file_decoder

BUCKET_NAME = os.environ["BUCKET_NAME"]


def lambda_handler(event, context):

    try:
        if not event.get("isBase64Encoded"):
            return {"statusCode": 400, "body": "Esperado body base64"}

        fileData = file_decoder.getFileData(event)

        textractResponse = textract_service.analyzeImageBytes(fileData["Content"])
        print(f"Textract response: \n{textractResponse}")

        finalResult = nfe_extraction_pipeline.extractNFEData(textractResponse)

        print("==== Resultado final ====")
        nfe_utils.printData(finalResult)

        return {"statusCode": 200, "body": json.dumps(finalResult)}

    except Exception as e:
        print(f"Erro: \n{e}")
        return {
            "statusCode": 500,
            "body": json.dumps({"message": str(e) or "Erro interno do servidor"}),
        }
