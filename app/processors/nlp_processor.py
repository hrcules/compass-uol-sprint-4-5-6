# <BLOCKTYPE/LABEL>: <name>
# Associação do dado baseado no tipo/label do bloco
DATA_GUIDE = {
    "VENDOR_NAME": "nome_emissor",

    "CNPJ": "CNPJ_emissor",

    "ADDRESS_BLOCK": "endereco_emissor",

    "CPF/CNPJ DO CONSUMIDOR": "CNPJ_CPF_consumidor",
    "CPF/CNPJ CONSUMIDOR": "CNPJ_CPF_consumidor",
    "CPF": "CNPJ_CPF_consumidor",

    "INVOICE_RECEIPT_DATE": "data_emissao",

    "EXTRATO NO.": "numero_nota_fiscal",
    "EXTRATO N°": "numero_nota_fiscal",

    "SAT NO.": "serie_nota_fiscal",
    "SAT N°": "serie_nota_fiscal",

    "TOTAL": "valor_total",

    "AMOUNT_PAID": "forma_pgto"
}

ALLOWED_TYPES = [
    "OTHER",
    "VENDOR_NAME",
    "ADDRESS_BLOCK",
    "INVOICE_RECEIPT_ID",
    "INVOICE_RECEIPT_DATE",
    "TOTAL",
    "AMOUNT_PAID"
]

# Retorna um hashmap mais compacto, contendo apenas as informações que vamos usar
def extractBlockData(data):
    label = data.get("LabelDetection") and data.get("LabelDetection")["Text"].replace(":", "").strip()
    value = data.get("ValueDetection") and data.get("ValueDetection")["Text"]
    blockType = data["Type"]["Text"]
    confidence = data["Type"]["Confidence"]

    return {
        "Type": blockType,
        "Label": label,
        "Value": value,
        "Confidence": confidence
    }

def analyzeJson(json):
    data = {}
    
    for value in json["ExpenseDocuments"][0]["SummaryFields"]:
        textType = value["Type"]["Text"]
        
        if textType.upper() not in ALLOWED_TYPES:
            continue
    
    return data