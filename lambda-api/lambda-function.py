import boto3
import base64
import json
import traceback

from requests_toolbelt.multipart import decoder

s3_client = boto3.client("s3")
textract_client = boto3.client("textract")


def lambda_handler(event, context):
    BUCKET_NAME = "dataset-textract-nf"

    try:
        body_bytes = base64.b64decode(event["body"])
        content_type = event["headers"].get("content-type")

        if not content_type:
            return {
                "statusCode": 400,  
                "body": json.dumps({"message": "'content-type' faltante."}),
            }

        multipart_data = decoder.MultipartDecoder(body_bytes, content_type)
        filename = "unknown_file"
        file_content = None

        for part in multipart_data.parts:
            headers = {
                k.decode("utf-8").lower(): v.decode("utf-8")
                for k, v in part.headers.items()
            }
            disposition = headers.get("content-disposition")
            if not disposition:
                continue

            if "filename" in disposition:
                params = dict(
                    x.strip().split("=") for x in disposition.split(";") if "=" in x
                )
                filename = params.get("filename", '"unknown_file"').strip('"').strip()
                file_content = part.content

        if file_content is None:
            return{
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
            Document={'S3Object': {'Bucket': BUCKET_NAME, 'Name': object_key}}
        )

        extracted_data = {}
        for expense_doc in response.get("ExpenseDocuments", []):
            for summary_field in expense_doc.get("SummaryFields", []):
                field_type = summary_field.get("Type", {}).get("Text")
                field_value = summary_field.get("ValueDetection", {}).get("Text")
                if field_type and field_value:
                    extracted_data[field_type] = field_value

        if not extracted_data:
            return {
                "statusCode": 200,  
                "body": json.dumps(
                    {"message": "Arquivo processado, mas nenhum dado foi extraído."}
                ),
            }

        print(f"Dados extraídos: {extracted_data}")

        return {
            "statusCode": 201,
            "body": json.dumps(
                {
                    "message": "Arquivo processado e dados coletados com sucesso.",
                    "filename": filename,
                    "extracted_data": extracted_data,
                }
            ),
        }

    except ValueError as e:
        return {"statusCode": 400, "body": json.dumps({"message": str(e)})}
    except Exception as e:
        print(traceback.format_exc())
        return {
            "statusCode": 500,
            "body": json.dumps(
                {"message": "Erro interno ao processar a request.", "error": str(e)}
            ),
        }
