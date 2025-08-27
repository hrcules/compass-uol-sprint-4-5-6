import spacy
import re #Biblioteca para procurar padrões em textos

# Modelo de português
nlp = spacy.load("pt_core_news_sm")

def tratar_dados(texto_extraido):
    texto = " ".join(texto_extraido)
    doc = nlp(texto) #Usado para transformar texto simples em algo mais estruturado e inteligente

    # Extrair entidades(pode ajudar com nome e local caso a busca não encontre um padrão)
    entidades = {ent.label_: ent.text for ent in doc.ents}

    # Função auxiliar para buscar com regex
    def buscar(padrao):
        resultado = re.search(padrao, texto, re.IGNORECASE)
        return resultado.group(1) if resultado else None

    # Detectar forma de pagamento
    if "pix" in texto.lower():
        forma_pgto = "pix"
    elif "dinheiro" in texto.lower():
        forma_pgto = "dinheiro"
    elif "cartão" in texto.lower():
        forma_pgto = "cartão"
    else:
        forma_pgto = "outros"

    # Dicionário com dados tratados
    dados = {
        "nome_emissor": next((linha for linha in texto_extraido if "supermercado" in linha.lower() or "mercado" in linha.lower()), None) or entidades.get("ORG"),
        "CNPJ_emissor": buscar(r"(\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})"),
        "endereco_emissor": next((linha for linha in texto_extraido if "endereço" in linha.lower()), None) or entidades.get("LOC"),
        "CNPJ_CPF_consumidor": buscar(r"(\d{3}\.\d{3}\.\d{3}-\d{2})"),
        "data_emissao": buscar(r"(\d{2}/\d{2}/\d{4})"),
        "numero_nota_fiscal": buscar(r"n[oº]?[^\d]*(\d{5,8})"),
        "serie_nota_fiscal": buscar(r"s[ée]rie[^\d]*(\d{1,4})"),
        "valor_total": buscar(r"r\$\s*(\d+,\d{2})"),
        "forma_pgto": forma_pgto
    }
    return dados
