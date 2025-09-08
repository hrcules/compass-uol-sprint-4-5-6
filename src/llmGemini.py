import json
import urllib.request


def uso_gemini(api_key, dados_nota_fiscal, texto_textract):
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key
    }

    # Instruções de contexto
    contexto = """
    You are an expert AI specialized in extracting and validating data from Brazilian tax documents (Notas Fiscais). 
    You will receive two inputs:
    1. A raw text extracted from Amazon Textract's `detect_document_text`.
    2. A dictionary of structured data processed by SpaCy from that text.

    **Your Goal:**
    Validate and correct the SpaCy-processed dictionary using the raw text as reference. 
    Ensure the final result is a clean and accurate JSON strictly following the model below.

    **Processing Rules:**
    - Compare the raw text with the provided SpaCy dictionary.
    - Correct any inconsistencies or incomplete words (e.g., "SUPERMERCAOO GIGA" → "SUPERMERCADO GIGA").
    - If SpaCy extraction is missing or incorrect, fix it based on the raw text.
    - If a value cannot be found in either input, leave the corresponding field as a "None" string, not null.
    - Use contextual knowledge to infer corrections when possible.
    - Respond **ONLY** with the final JSON object. Do not include explanations, code, or any other text.
    - The forma_pgto field must return only dinheiro/pix or outros

    **JSON Model:**
    {
        "nome_emissor": "<nome-fornecedor>",
        "CNPJ_emissor": "00.000.000/0000-00",
        "endereco_emissor": "<endereco-fornecedor>",
        "CNPJ_CPF_consumidor": "000.000.000-00",
        "data_emissao": "00/00/0000",
        "numero_nota_fiscal": "123456",
        "serie_nota_fiscal": "123",
        "valor_total": "0000.00",
        "forma_pgto": "<dinheiro/pix/outros>"
    }
    """

    # Monta o prompt
    prompt = f"""
    Contexto:
    {contexto}

    Dicionário processado pelo SpaCy:
    {json.dumps(dados_nota_fiscal, indent=4)}

    Texto extraído pelo Textract:
    {texto_textract}

    Gere o JSON final corrigido:
    """

    body = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }

    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")

    with urllib.request.urlopen(req) as resp:
        resp_data = resp.read().decode("utf-8")
        resposta = json.loads(resp_data)

    # Extrai o texto do Gemini
    try:
        resposta_texto = resposta["candidates"][0]["content"]["parts"][0]["text"].strip()

        # Corrige caso venha com ```json ... ```
        if resposta_texto.startswith("```"):
            resposta_texto = resposta_texto.strip("`")          # remove crases
            resposta_texto = resposta_texto.replace("json", "", 1).strip()

        resposta_json = json.loads(resposta_texto)

    except Exception as e:
        raise ValueError(f"Erro ao processar resposta do Gemini: {resposta}")

    return resposta_json
