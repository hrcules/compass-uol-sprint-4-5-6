import boto3
import os
import json
import re

try:
    SSO_PROFILE = boto3.session.Session().available_profiles[0]
    session = boto3.Session(profile_name=SSO_PROFILE)
    bedrock = session.client("bedrock-runtime")
except Exception as e:
    print(f"Erro ao criar sessão Boto3 para Bedrock: {e}. Verifique a configuração.")
    # Fallback para autenticação padrão
    bedrock = boto3.client(
        service_name="bedrock-runtime", region_name=os.getenv("AWS_REGION")
    )


def titanFineTune(data):
    """
    Usa uma LLM (Amazon Titan Lite no Bedrock) com um prompt 
    para revisar, limpar e formatar os dados.
    """
    prompt = f"""
    Você receberá um JSON contendo elementos extraídos de uma **nota fiscal brasileira**. Seu trabalho é gerar um novo JSON com os seguintes campos:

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
    - "cartão de crédito" ou "Cartão Crédito" → "cartao_credito"
    - "cartão de débito" → "cartao_debito"
    - "dinheiro" → "dinheiro"
    - "pix" → "pix"
    - Qualquer outra forma → "outros"

    3. **valor_total**:
    - Remova símbolos como "R$"
    - Troque vírgula por ponto
    - Sempre formatado como string com duas casas decimais (ex: "123.45")
    
    5. **A resposta deve conter apenas o objeto JSON de saída. Sem texto explicativo. Sem mensagens adicionais. Apenas o JSON.**
        Exemplo do formato de saída:
            {{
                "nome_emissor": "<nome-estabelecimento>",
                "CNPJ_emissor": "<cnpj-emissor",
                "endereco_emissor": "<endereco-fornecedor>",
                "CNPJ_CPF_consumidor": "<cpf do consumidor>",
                "data_emissao": "data-emissao",
                "numero_nota_fiscal": "<numero/extrato da nota fiscal>",
                "serie_nota_fiscal": "xxx",
                "valor_total": "<valor total da compra>",
                "forma_pgto": "<forma-pagamento>"
            }}

    4. **Campos não identificados**: Se não encontrar um campo com base nos dados do JSON fornecido, use o valor `null`. Nunca coloque dados genericos e não preencha somente com zeros.

    Aqui está o JSON de entrada: 
    {json.dumps(data, indent=2)}
"""
    
    body = json.dumps(
        {
            "inputText": prompt,
            "textGenerationConfig": {
                "maxTokenCount": 2048,
                "temperature": 0.1,
                "topP": 0.9,
            },
        }
    )

    try:
        response = bedrock.invoke_model(
            body=body,
            modelId="amazon.titan-text-lite-v1",
            accept="application/json",
            contentType="application/json",
        )

        response_text = response["body"].read().decode("utf-8")
        response_body = json.loads(response_text)
        json_text = response_body.get("results")[0].get("outputText")
        
        match = re.search(r"\{[\s\S]*\}", json_text, re.DOTALL)

        if match:
            clean_json_text = match.group(0)
            return False, json.loads(clean_json_text)
        else:
            print(f"LLM não retornou um JSON válido \n{json_text}")
            with open("output.json", "w") as js:
                json.dump(json_text, js, indent=4)
            return True, {}

    except Exception as e:
        print(f"Erro ao chamar ou processar a resposta da LLM (Titan): {e}")
        return True, data
