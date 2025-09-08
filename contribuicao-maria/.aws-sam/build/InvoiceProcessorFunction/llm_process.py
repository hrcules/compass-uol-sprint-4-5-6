# -*- coding: utf-8 -*-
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
    error_message = "ERRO: A variavel de ambiente 'GEMINI_API_KEY' nao foi definida."
    logger.error(error_message)
    raise RuntimeError(error_message)

def refinementGemini(invoice_text: str) -> str:
    prompt_for_gemini = f"""
    Voce atua como um analisador de notas fiscais.
    Examine cuidadosamente o conteudo do documento e forneca um JSON contendo os seguintes campos:
    "nome_emissor", "CNPJ_emissor", "endereco_emissor",
    "CNPJ_CPF_consumidor", "data_emissao", "numero_nota_fiscal",
    "serie_nota_fiscal", "valor_total", "forma_pgto".

    Regras importantes:
    1. O campo "numero_nota_fiscal" pode aparecer como "Numero", "No", "Extrato no", "Nota Fiscal no" ou "SAT no".
    2. O campo "serie_nota_fiscal" pode aparecer como "Serie", "Serie", "Serie no", "No. Serie", "NFC-e no ... Serie ...".
    3. Sempre extraia a serie se houver, mesmo que apareca isolada em outra linha.
    4. Para campos nao identificados, use None.
    5. Retorne apenas o JSON, formatado e indentado, sem explicacoes extras.

    Exemplo 1:
    Texto:
    Fornecedor: Livraria Saber
    CNPJ: 45.678.123/0001-55
    Endereco: Rua do Comercio, 200, Centro, Curitiba, PR
    Data: 10/09/2025
    Numero: 1020 Serie: 3
    Valor total: 150.75
    Forma de pagamento: Cartao de Credito

    Saida:
    {{
    "nome_emissor": "Livraria Saber",
    "CNPJ_emissor": "45.678.123/0001-55",
    "endereco_emissor": "Rua do Comercio, 200, Centro, Curitiba, PR",
    "CNPJ_CPF_consumidor": None,
    "data_emissao": "10/09/2025",
    "numero_nota_fiscal": "1020",
    "serie_nota_fiscal": "3",
    "valor_total": "150.75",
    "forma_pgto": "cartao de credito"
    }}
    
    Exemplo 2:
    Texto:
    Fornecedor: Mercado Central
    CNPJ: 11.222.333/0001-66
    Endereco: Av. Central, 500, Bairro Centro, Belo Horizonte, MG
    Data: 12/10/2025
    Numero: 5500 Serie: 1
    Valor total: 78.20
    Forma de pagamento: PIX

    Saida:
    {{
    "nome_emissor": "Mercado Central",
    "CNPJ_emissor": "11.222.333/0001-66",
    "endereco_emissor": "Av. Central, 500, Bairro Centro, Belo Horizonte, MG",
    "CNPJ_CPF_consumidor": "98.765.432/0001-11",
    "data_emissao": "12/10/2025",
    "numero_nota_fiscal": "5500",
    "serie_nota_fiscal": "1",
    "valor_total": "78.20",
    "forma_pgto": "pix"
    }}
    
    Exemplo 3:
    Texto:
    Fornecedor: Cafe & Companhia
    CNPJ: 99.888.777/0001-44
    Endereco: Rua das Acacias, 45, Centro, Porto Alegre, RS
    CPF do consumidor: 123.456.789-10
    Data: 05/11/2025
    Numero: 305 Serie: 2
    Valor total: 35.50
    Forma de pagamento: Dinheiro

    Saida:
    {{
    "nome_emissor": "Cafe & Companhia",
    "CNPJ_emissor": "99.888.777/0001-44",
    "endereco_emissor": "Rua das Acacias, 45, Centro, Porto Alegre, RS",
    "CNPJ_CPF_consumidor": "123.456.789-10",
    "data_emissao": "05/11/2025",
    "numero_nota_fiscal": "305",
    "serie_nota_fiscal": "2",
    "valor_total": "35.50",
    "forma_pgto": "dinheiro"
    }}

    Texto para analise:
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
        error_message = "Falha ao analisar a nota fiscal com o servico de IA."
        logger.error(f"{error_message} Detalhe: {error}")
        return json.dumps({"erro": error_message}, indent=4, ensure_ascii=False)