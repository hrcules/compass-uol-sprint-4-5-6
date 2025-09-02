import spacy
from spacy.matcher import Matcher

def formatar_cnpj(numeros: str) -> str:
    return f"{numeros[:2]}.{numeros[2:5]}.{numeros[5:8]}/{numeros[8:12]}-{numeros[12:]}"

def formatar_cpf(numeros: str) -> str:
    return f"{numeros[:3]}.{numeros[3:6]}.{numeros[6:9]}-{numeros[9:]}"

nlp = spacy.load("pt_core_news_lg")

def refinandoDados(nfExtraida):
    matcher = Matcher(nlp.vocab)
    doc = nlp(nfExtraida)

    saida = {
        "CNPJ_emissor": None,
        "CNPJ_CPF_consumidor": None,
        "forma_pagamento": None,
        "data_emissao": None,
    }

    #CNPJ
    padrao_cnpj_formatado = [
        {"SHAPE": "dd.ddd.ddd/"},
        {"SHAPE": "dddd-dd"}
    ]

    padrao_cnpj_so_numeros = [
        {"IS_DIGIT": True, "LENGTH": 14}
    ]

    #CPF
    padrao_cpf_formatado = [
        {"SHAPE": "ddd.ddd."},
        {"SHAPE": "ddd-dd"}
    ]

    padrao_cpf_so_numeros = [
        {"IS_DIGIT": True, "LENGTH": 11}
    ]

    # Forma de Pagamento
    formas = ["dinheiro", "pix", "credito", "crédito", "debito", "débito", "cartao", "cartão"]

    padrao_forma_pagamento = [
        [{"LOWER": {"IN": ["forma", "total", "meio"]}}, {"LOWER": "pagamento", "OP": "?"}, {"OP": "{0,5}"}, {"LOWER": {"IN": formas}}]
    ]

    #Data da emissão
    padrao_data_emissao = [
        {"SHAPE": "dd/dd/dddd"}
    ]

    matcher.add("dt_emissao", [padrao_data_emissao])
    matcher.add("forma_pagamento", padrao_forma_pagamento)
    matcher.add("CPF", [padrao_cpf_formatado, padrao_cpf_so_numeros])
    matcher.add("CNPJ", [padrao_cnpj_formatado, padrao_cnpj_so_numeros])
    matches = matcher(doc)

    for id, comeco, fim in matches:
        span = doc[comeco:fim]
        label = nlp.vocab.strings[id]
        texto_limpo = span.text.strip().replace(" ", "")
        span = doc[comeco:fim]
        if label == "CNPJ":
            if texto_limpo.isdigit() and len(texto_limpo) == 14:
                saida["CNPJ_emissor"] = formatar_cnpj(texto_limpo)
            else:
                saida["CNPJ_emissor"] = texto_limpo
        elif label == "CPF":
            if texto_limpo.isdigit() and len(texto_limpo) == 11:
                saida["CNPJ_CPF_consumidor"] = formatar_cpf(texto_limpo)
            else:
                saida["CNPJ_CPF_consumidor"] = texto_limpo
        elif label == "forma_pagamento":
            forma = span[-1].text.lower()
            saida["forma_pagamento"] = forma
        elif label == "dt_emissao":
            saida["data_emissao"] = texto_limpo
    
    if saida["CNPJ_CPF_consumidor"] is None:
        saida["CNPJ_CPF_consumidor"] = "CPF do consumidor não informado"

    print(saida)