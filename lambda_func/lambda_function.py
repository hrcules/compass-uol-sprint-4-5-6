import json
import base64
import os
import boto3
import email
import urllib.parse
import urllib.request

BucketName = os.environ.get("BUCKET_NAME")
S3Client = boto3.client("s3")
TextractClient = boto3.client("textract")
gemini_api_key = os.environ.get("GEMINI_API_KEY")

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

def extrair_dados(extrair_texto):
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
    prompt = f"""
            Análise o texto de uma nota fiscal e retorne um objeto com um json e retorne os campos: 
            "nome_emissor": "<nome-fornecedor>",
            "CNPJ_emissor": "00.000.000/0000-00",
            "endereco_emissor": "<endereco-fornecedor>",
            "CNPJ_CPF_consumidor": "000.000.000-00",
            "data_emissao": "00/00/0000",
            "numero_nota_fiscal": "123456",
            "serie_nota_fiscal": "123",
            "valor_total": "0000.00",
            "forma_pgto": "<dinheiropix/outros>"
           
            Importante: para campos não identificados, colocar None.
            Texto da nota fiscal: 
            ---
            {extrair_texto}
            ---    
            """
    data = {
        "content": [{
            "parts": [{
                "text": prompt
            }]
        }]
    }    

    json_data = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=json_data, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as response: 
            response_body = json.loads(response.read())
            json_response_text = response_body["candidates"][0]["content"]['parts'][0]['text']
            
            if json_response_text.strip().startswith("```json"):
                json_response_text = json_response_text.strip()[7:-3]
            
            print(json_response_text)
            return json.loads(json_response_text)
   
    except Exception as e:
        print(f"Erro ao chamar a api {e}")
       
        if hasattr(e, "read"):
            print(f"Detalhe do erro: {e.read().decode()}")
    
