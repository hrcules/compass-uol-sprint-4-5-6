import spacy
from spacy.matcher import Matcher

nlp = spacy.load("pt_core_news_lg")
matcher = Matcher(nlp.vocab)

#def refinandoDados(conteudo_nf):
    # Adaptar depois...

teste = "Cruzeiro Automacao Comercial Ltda. CNPJ: 92.101.146/0001-41 E:0290169135 Rua Balduino Darrigo, 1044, Santa Catarina, Caxias do Sul, RS DANFE NFC-e-Documento Auxiliar de Note Fiscal Eletronica pera Consumidor Final Via Estabelecimento NFC-e não permite aproveitamento de crédito de ICMS NFC-e EMITIDA EM AMBIENTE DE TESTE SEM VALOR FISCAL Item EAN Descrição Qtde Un Vl Unit VI Total 1 0000002000107 Pao Frances Kg 1,000 KG 5.99 5,99 Qtd Total de Itens 1 VALOR TOTAL R$ 5,99 DESCONTO TOTAL R$ 0,00 FORMA PAGAMENTO VALOR PAGO R$ Dinheiro 5.99 Tributos Totais Incidentes (Lei Fed. 12.741 /2012) 0,01 N°:000000139 Serie:2 01/04/2014 13:27:08 Consulte pela Chave de Acesso em http I/www nfe rs gov or CHAVE DE ACESSO 4314 0492 1011 4600 0141 6500 2000 0001 3910 0000 CONSUMIDOR Consumidor não informado Consulta via leitor de QR Code Protocolo de Autorização: 143140000383722 OBRIGADO! PDV Cruzeiro Automação NFC-e versão 4.2.0.1 CX:2 COO:000000139 Lj:01 Oper:Cristiano L Fochesatt"
teste2 = "PAPELMAX PAPELMAX PAPELARIA INFORMATICA E PRESENTES RUA PADRE AUGUSTO 98 CENTRO MONTES CLAROS MG 39400053 CNPJ 33720521000172 IE 0034533560059 TELEFONE: (38)3214-2100 DANFE NFC-e DOCUMENTO AUXILIAR DA NOTA FISCAL ELETRONICA CONSUMIDOR FINAL CODIGO DESCRICAO QTD UN VL UNIT VL TOTAL 8314 ETIQUETA 14948-1C 149X48 1 COLUNA PIMACO CX 3000 UNDS 1,000 CX 191,00 191,00 1 QTD TOTAL DE ITENS: 191,00 VALOR TOTAL R$ 191,00 VALOR A PAGAR R$ VALOR PAGO MEIO PAGAMENTO 191,00 CARTAO DE DEBITO http://nfce.fazenda.mg.gov.br/portalnfce CONSULTA PELA CHAVE DE ACESSO EM 312010337205210017265001000326301.5819104 CONSUMIDOR CPF: 03572972612 MARCELO EDUA RDO FREITAS RUA JOSE MARIA ALKMIN 133 JA RDIM SAO LUIZ MONTES CLAROS MG 39401047 NFCe 000032630 SERIE 001 23/10/20 09:45:01 PROTOCOLO AUTORIZACAO: 131201982249060 DATA AUTORIZACAO: 23/10/2020 09:45:04 REPRESENTANTE: 1 ALESSANDRA"
doc = nlp(teste)

# Filtra CNPJ
padrao_cnpj_formatado = [
    {"LOWER": "cnpj"},
    {"IS_PUNCT": True, "OP": "?"},
    {"SHAPE": "dd.ddd.ddd/"},
    {"SHAPE": "dddd-dd"}
]

padrao_cnpj_so_numeros = [
    {"LOWER": "cnpj"},
    {"IS_PUNCT": True, "OP": "?"},
    {"IS_DIGIT": True, "LENGTH": 14}
]

matcher.add("CNPJ", [padrao_cnpj_formatado, padrao_cnpj_so_numeros])

# Filtra CPF
padrao_cpf_formatado = [
    {"LOWER": "cpf"},
    {"IS_PUNCT": True, "OP": "?"},
    {"SHAPE": "ddd.ddd.ddd-"},
    {"SHAPE": "dd"}
]

padrao_cpf_so_numeros = [
    {"LOWER": "cpf"},
    {"IS_PUNCT": True, "OP": "?"},
    {"IS_DIGIT": True, "LENGTH": 11}
]

matcher.add("CPF", [padrao_cpf_formatado, padrao_cpf_so_numeros])

matches = matcher(doc)

for id, começo, fim in matches:
    label = nlp.vocab.strings[id]
    span = doc[começo:fim]
    numero = span[1:].text if span[0].lower_ in ("cpf", "cnpj") else span.text
    print(f"{label} encontrado:", numero)