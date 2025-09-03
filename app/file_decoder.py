import base64
from email.parser import BytesParser
from email.policy import default


def getFileData(event):
    try:
        bodyBytes = base64.b64decode(event["body"])
    except Exception as e:
        print(f"Erro ao decodificar base64: {e}")
        raise Exception("Body base64 inválido")

    headers = {}

    for k, v in event.get("headers", {}).items():
        headers[k.lower()] = v

    contentType = headers.get("content-type")

    if not contentType:
        print(f"Não foi encontrado o campo de 'Content-Type'")
        raise Exception("Header 'Content-Type' não encontrado")

    fakeRequest = f"Content-Type: {contentType}\r\n\r\n".encode() + bodyBytes
    msg = BytesParser(policy=default).parsebytes(fakeRequest)

    filePart = None

    for part in msg.iter_parts():
        if part.get_content_disposition() == "form-data":
            if part.get_param("name", header="Content-Disposition") == "file":
                filePart = part
                break

    if not filePart:
        print(f"Não foi encontrado o campo 'file' dentro do corpo da requisição")
        raise Exception("Campo 'file' não encontrado")

    fileContent = filePart.get_payload(decode=True)
    fileName = filePart.get_filename() or "unnamed"

    return {"ContentType": contentType, "Content": fileContent, "Name": fileName}
