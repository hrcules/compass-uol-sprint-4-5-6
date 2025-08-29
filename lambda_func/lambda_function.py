import json
import base64
import os
import boto3
import email

BucketName = os.environ.get("BUCKET_NAME", "bucket-projeto3-iara")
S3Client = boto3.client("s3")
TextractClient = boto3.client("textract")

def ExtractTextFromDocument(FileBytes: bytes) -> list:
    Response = TextractClient.detect_document_text(Document={"Bytes": FileBytes})
    Lines = [
        Block["Text"]
        for Block in Response.get("Blocks", [])
        if Block["BlockType"] == "LINE"
    ]
    return Lines

def lambda_handler(Event, Context):
    try:
        headers = Event.get("headers") or Event.get("params", {}).get("header", {})
        content_type = next(
            (headers[key] for key in headers if key.lower() == "content-type"),
            None,
        )
        if not content_type:
            raise ValueError("Header 'Content-Type' não encontrado.")

        body_decodificado = base64.b64decode(Event["body"])
        msg = email.message_from_bytes(
            b"Content-Type: " + content_type.encode() + b"\r\n" + body_decodificado
        )

        for part in msg.get_payload():
            if part.get_filename():
                original_name = part.get_filename()
                file_content = part.get_payload(decode=True)

                S3Client.put_object(Bucket=BucketName, Key=original_name, Body=file_content)

                extracted_lines = ExtractTextFromDocument(file_content)

                return {
                    "statusCode": 200,
                    "body": json.dumps(
                        {
                            "arquivo": original_name,
                            "linhas_extraidas": len(extracted_lines),
                            "conteudo": extracted_lines
                        },
                        ensure_ascii=False,
                    ),
                }

        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Nenhum arquivo encontrado no multipart."}),
        }

    except TextractClient.exceptions.UnsupportedDocumentException:
        return {
            "statusCode": 400,
            "body": json.dumps(
                {"error": "Formato de documento não suportado pelo Textract (use JPG, PNG ou PDF)."}
            ),
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)}),
        }