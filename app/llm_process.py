import os
import json
import google.generativeai as genai
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

try:
    gemini_api_key = os.environ['GEMINI_API_KEY'] 
    genai.configure(api_key=gemini_api_key)

except KeyError:
    error_message = "ERRO: A variável de ambiente 'GEMINI_API_KEY' não foi definida."
    logger.error(error_message)
    raise RuntimeError(error_message)

def refinementGemini(invoice_text: str) -> str:
    prompt_for_gemini = f"""
    Você é um extrator de dados de notas fiscais.
    Analise o texto e retorne um JSON com os campos:
    "nome_emissor", "CNPJ_emissor", "endereco_emissor",
    "CNPJ_CPF_consumidor", "data_emissao", "numero_nota_fiscal",
    "serie_nota_fiscal", "valor_total", "forma_pgto".

    Regras importantes:
    1. O campo "numero_nota_fiscal" pode aparecer como "Número", "Nº", "Extrato nº", "Nota Fiscal nº" ou "SAT nº".
    2. O campo "serie_nota_fiscal" pode aparecer como "Série", "Serie", "Série nº", "No. Série", "NFC-e nº ... Série ...".
    3. Sempre extraia a série se houver, mesmo que apareça isolada em outra linha.
    4. Para campos não identificados, use None.
    5. Retorne apenas o JSON, formatado e indentado, sem explicações extras.

    Exemplo 1:
    Texto:
    Fornecedor: Supermercado ABC Ltda
    CNPJ: 12.345.678/0001-99
    Endereço: Rua das Flores, 123, Centro, São Paulo, SP
    Data: 01/09/2025
    Número: 12345 Série: 1
    Valor total: 250.00
    Forma de pagamento: PIX
    
    Saída:
    {{
    "nome_emissor": "Supermercado ABC Ltda",
    "CNPJ_emissor": "12.345.678/0001-99",
    "endereco_emissor": "Rua das Flores, 123, Centro, São Paulo, SP",
    "CNPJ_CPF_consumidor": None,
    "data_emissao": "01/09/2025",
    "numero_nota_fiscal": "12345",
    "serie_nota_fiscal": "1",
    "valor_total": "250.00",
    "forma_pgto": "pix"
    }}
    
    Exemplo 2:
    Texto:
    Fornecedor: Padaria Pão Quente
    CNPJ: 98.765.432/0001-11
    Endereço: Av. Brasil, 500, Centro, Rio de Janeiro, RJ
    Data: 15/08/2025
    Número: 9876 Série: 2
    Valor total: 50.00
    Forma de pagamento: Dinheiro
    
    Saída:
    {{
    "nome_emissor": "Padaria Pão Quente",
    "CNPJ_emissor": "98.765.432/0001-11",
    "endereco_emissor": "Av. Brasil, 500, Centro, Rio de Janeiro, RJ",
    "CNPJ_CPF_consumidor": None,
    "data_emissao": "15/08/2025",
    "numero_nota_fiscal": "9876",
    "serie_nota_fiscal": "2",
    "valor_total": "50.00",
    "forma_pgto": "dinheiro"
    }}
    
    Exemplo 3:
    Texto:
    Fornecedor: Loja de Eletrônicos XPTO
    CNPJ: 11.222.333/0001-44
    Endereço: Rua das Palmeiras, 45, Centro, Belo Horizonte, MG
    CPF do consumidor: 123.456.789-00
    Data: 20/07/2025
    Número: 555 Série: 5
    Valor total: 1999.90
    Forma de pagamento: Cartão de Crédito
    
    Saída:
    {{
    "nome_emissor": "Loja de Eletrônicos XPTO",
    "CNPJ_emissor": "11.222.333/0001-44",
    "endereco_emissor": "Rua das Palmeiras, 45, Centro, Belo Horizonte, MG",
    "CNPJ_CPF_consumidor": "123.456.789-00",
    "data_emissao": "20/07/2025",
    "numero_nota_fiscal": "555",
    "serie_nota_fiscal": "5",
    "valor_total": "1999.90",
    "forma_pgto": "cartão de crédito"
    }}

    Texto para análise:
    ---
    {invoice_text}
    ---
    """

    try:
        model = genai.GenerativeModel('gemini-1.5-flash-latest')
        gemini_response = model.generate_content(prompt_for_gemini)

        response_text = gemini_response.text.strip()
        cleaned_text = response_text.replace("```json", "").replace("```", "")
        extracted_data = json.loads(cleaned_text)
        return extracted_data 
    except Exception as error:
        error_message = "Falha ao analisar a nota fiscal com o serviço de IA."
        logger.error(f"{error_message} Detalhe: {error}")
        return json.dumps({"erro": error_message}, indent=4, ensure_ascii=False)