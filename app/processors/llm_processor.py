
from google import genai
import json, re, os
from app.logger import log_event

GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
client = genai.Client(api_key=GOOGLE_API_KEY)

def gemini_extract_data(data):

    prompt = f"""
        Você receberá um JSON contendo elementos extraídos de uma nota fiscal brasileira. Seu trabalho é gerar um novo JSON com os seguintes campos:

        - "nome_emissor"
        - "CNPJ_emissor"
        - "endereco_emissor"
        - "CNPJ_CPF_consumidor"
        - "data_emissao"
        - "numero_nota_fiscal"
        - "serie_nota_fiscal"
        - "valor_total"
        - "forma_pgto"

        Regras:

        1. Utilize **exclusivamente os dados fornecidos no JSON de entrada**. **Não invente, não preencha com exemplos genéricos.**

        2. **forma_pgto**: Classifique a forma de pagamento da seguinte maneira:
        - "cartão de crédito" ou "cartão crédito" → "cartao_credito"
        - "cartão de débito" ou "cartão débito" → "cartao_debito"
        - "dinheiro" → "dinheiro"
        - "pix" → "pix"
        - Qualquer outra forma → "outros"

        3. **valor_total**:
        - Remova simbolos como "R$" e deixe somente os números.
        
        5. **A resposta deve conter apenas o objeto JSON de saída. Sem texto explicativo. Sem mensagens adicionais. Apenas o JSON.**
            Exemplo do formato de saída:
                {{
                    "nome_emissor": "<nome-estabelecimento>",
                    "CNPJ_emissor": "xx.xxx.xxx/xxxx-xx",
                    "endereco_emissor": "<endereco-fornecedor>",
                    "CNPJ_CPF_consumidor": "xxx.xxx.xxx-xx",
                    "data_emissao": "xx/xx/xxxx",
                    "numero_nota_fiscal": "xxxx",
                    "serie_nota_fiscal": "xxx",
                    "valor_total": "00.00",
                    "forma_pgto": "<forma-pagamento>"
                }}

        4. **Campos não identificados**: Se não encontrar um campo com base nos dados do JSON fornecido, use o valor `None`.

        Aqui está o JSON de entrada: 
        {json.dumps(data, indent=2)}
    """

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=prompt,
        )

        match = re.search(r'\{.*\}', response.text, re.DOTALL)

        if match:
            jsonResponse = json.loads(match.group())
            return False, jsonResponse
        else:
            log_event("Gemini não retornou um JSON válido.")
            return True, None
        
    except Exception as e:
        log_event(f"Erro ao chamar ou processar a resposta da LLM (Gemini): {e}")
        return True, None
