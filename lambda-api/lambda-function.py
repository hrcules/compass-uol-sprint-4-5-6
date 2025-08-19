import boto3
import base64
import json
import traceback

from requests_toolbelt.multipart import decoder


def lambda_handler(event, context):
    BUCKET_NAME = "dataset-textract-nf"
    try:
        body_bytes = base64.b64decode(event["body"])
        content_type = event["headers"].get("content-type")

        if not content_type:
            raise ValueError("'content-type' faltante.")

        multipart_data = decoder.MultipartDecoder(body_bytes, content_type)

        filename = "unknown_file"
        file_content = None
        other_form_fields = {}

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
                filename = params.get("filename", '"unknown_file"').strip('"')
                file_content = part.content

            elif "name" in disposition:
                params = dict(
                    x.strip().split("=") for x in disposition.split(";") if "=" in x
                )
                field_name = params.get("name", '"unknown_field"').strip('"')
                other_form_fields[field_name] = part.text

        if file_content is None:
            raise ValueError("Nenhum arquivo encontrado no form com o campo 'file'.")

        s3 = boto3.client("s3")
        s3.put_object(Bucket=BUCKET_NAME, Key=filename, Body=file_content)

        print(f"Arquivo recebido: {filename}")
        print(f"Tamanho do arquivo: {len(file_content)} bytes")
        print(f"Outros campos: {other_form_fields}")

        return {
            "statusCode": 200,
            "body": json.dumps(
                {
                    "message": f"Arquivo {filename} recebido com sucesso.",
                    "fields": other_form_fields,
                }
            ),
        }

    except Exception as e:
        print(traceback.format_exc())
        return {
            "statusCode": 500,
            "body": json.dumps(
                {"message": "Erro interno ao processar a request.", "error": str(e)}
            ),
        }
