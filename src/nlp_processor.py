import spacy
import re #Biblioteca para procurar padrões em textos
import json

# Modelo de português
nlp = spacy.load("pt_core_news_sm")

def tratar_dados(texto_extraido):
    print("[INFO] Iniciando processamento NLP")
    print(f"[DEBUG] Texto recebido para NLP: {texto_extraido}")

    texto = " ".join(texto_extraido)
    doc = nlp(texto) #Usado para transformar texto simples em algo mais estruturado e inteligente

    linhas = texto_extraido
    entidades = {ent.label_: ent.text for ent in doc.ents}
    print(f"[DEBUG] Entidades encontradas: {entidades}")

    # Função auxiliar para aplicar regex em um texto
    def buscar(padrao, alvo=texto):
        resultado = re.search(padrao, alvo, re.IGNORECASE)
        return resultado.group(1).strip() if resultado else ""

    # Padrões comuns em notas fiscais brasileiras
    regex_cnpj   = r"CNPJ[:\s]*([\d\.\/\-]{14,18})"
    regex_cpf    = r"(?:CPF|CNPJ\s+do\s+Consumidor)[:\s]*([\d\.\/\-]{11,18})"
    regex_valor  = r"(?:VALOR\s+TOTAL|TOTAL\s+R\$?)\s*[:\-]?\s*([\d\.,]+)"
    regex_data   = r"(\d{2}[\/\-]\d{2}[\/\-]\d{4})"
    regex_numero = r"(?:Extrato\s*No\.?|N[ºO]?)\s*[:\-]?\s*(\d{5,10})"
    regex_serie  = r"S[ÉE]RIE[:\s]*([0-9]{1,4})"

    # Detecta a forma de pagamento com base em palavras-chave
    forma_pgto = "outros"
    if "pix" in texto.lower():
        forma_pgto = "dinheiro/pix"
    elif "dinheiro" in texto.lower():
        forma_pgto = "dinheiro/pix"
    elif "cartão" in texto.lower() or "credito" in texto.lower() or "débito" in texto.lower():
        forma_pgto = "outros"

    # Montagem do dicionário final com os campos padronizados
    dados = {
        "nome_emissor": next(
            (linha for linha in linhas if any(x in linha.lower() for x in ["ltda", "s.a", "eireli", "comércio", "supermercado", "cafe"])), 
            ""
        ) or entidades.get("ORG", ""),
        
        "CNPJ_emissor": buscar(regex_cnpj),

        "endereco_emissor": next(
            (linha for linha in linhas if any(x in linha.lower() for x in ["rua", "avenida", "av.", "rodovia", "alameda", "al."])), 
            ""
        ) or entidades.get("LOC", ""),

        "CNPJ_CPF_consumidor": buscar(regex_cpf),
        "data_emissao": buscar(regex_data),
        "numero_nota_fiscal": buscar(regex_numero),
        "serie_nota_fiscal": buscar(regex_serie),
        "valor_total": buscar(regex_valor),
        "forma_pgto": forma_pgto
    }

    print(f"[INFO] Dados finais estruturados: {json.dumps(dados,indent=2, ensure_ascii=False)}")
    return dados