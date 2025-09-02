from app.core import nfe_utils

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

# <BLOCKTYPE>: [LABELDETECTION ...]
# Algumas variações existentes para aquele tipo de bloco
ALLOWED_LABEL_PATTERNS = {
    "INVOICE_RECEIPT_ID": ["extrato n°", "extrato no.", "sat n°", "sat no."],
    "OTHER": ["cnpj", "cpf/cnpj do consumidor", "cpf/cnpj consumidor", "cpf", "sat no."]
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


def getLabelText(blockData):
    if (blockData.get("Label") is not None):
        return blockData["Label"].replace("\n", "")
    return ""

def getValueText(blockData):
    if (blockData.get("Value") is not None):
        return blockData["Value"].replace("\n", "")
    return ""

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

# Atualiza os dados correspondentes à key passada
def updateData(key, newData, data):
    DATA_TYPES = {
        "nome_emissor": str,
        "CNPJ_emissor": int,
        "endereco_emissor": str,
        "CNPJ_CPF_consumidor": int,
        "data_emissao": str,
        "numero_nota_fiscal": int,
        "serie_nota_fiscal": int,
        "valor_total": float,
        "forma_pgto": str
    }

    EXTRACT_FUNCS = {
        "nome_emissor": getValueText,
        "endereco_emissor": getValueText,
        "data_emissao": getValueText,
        "valor_total": getValueText,
        "forma_pgto": getLabelText
    }

    dtype = DATA_TYPES.get(key)
    output = ""
    
    # Formatamos o output baseado no tipo da key
    if (dtype == int):
        label = nfe_utils.extractDigits(newData.get("Label"))
        value = nfe_utils.extractDigits(newData.get("Value"))
        output = label if nfe_utils.toInteger(label) else value if nfe_utils.toInteger(value) else ""

    elif (dtype == float):
        label = nfe_utils.extractFloat(newData.get("Label"))
        value = nfe_utils.extractFloat(newData.get("Value"))
        output = label if nfe_utils.toFloat(label) else value if nfe_utils.toFloat(value) else ""
        output = nfe_utils.inferDecimal(output)
    
    # Se for <str> acessamos a função correspondente para decidir se usa 'Label' ou 'Value'
    elif key in EXTRACT_FUNCS:
        output = EXTRACT_FUNCS[key](newData)

    newData["Output"] = output

    # Se os novos dados forem mais confiáveis do que o existente, fazemos a substituição
    if key not in data or newData["Confidence"] > data[key]["Confidence"]:
        data[key] = newData

def analyzeJson(json):
    data = {}
    
    for value in json["ExpenseDocuments"][0]["SummaryFields"]:
        textType = value["Type"]["Text"]
        
        if textType.upper() not in ALLOWED_TYPES:
            continue
            
        blockData = extractBlockData(value)

        labelLower = blockData.get("Label") and blockData["Label"].lower()
        labelUpper = blockData.get("Label") and blockData["Label"].upper()
        
        if (textType == "OTHER"):
            if (labelLower in ALLOWED_LABEL_PATTERNS["OTHER"] and DATA_GUIDE.get(labelUpper)):
                updateData(DATA_GUIDE[labelUpper], blockData, data)
        
        else:
            if (ALLOWED_LABEL_PATTERNS.get(textType) and labelLower in ALLOWED_LABEL_PATTERNS[textType]):
                updateData(DATA_GUIDE[labelUpper], blockData, data)
            elif DATA_GUIDE.get(textType):
                updateData(DATA_GUIDE[textType], blockData, data)
    
    return data