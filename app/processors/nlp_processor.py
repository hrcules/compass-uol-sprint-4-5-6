from app.core import nfe_utils
from app.core.nfe_constants import DATA_GUIDE, ALLOWED_LABEL_PATTERNS, ALLOWED_BLOCK_TYPES
import re

def getLabelText(blockData):
    if (blockData.get("Label") is not None):
        return blockData["Label"].replace("\n", "")
    return None

def getValueText(blockData):
    if (blockData.get("Value") is not None):
        return blockData["Value"].replace("\n", "")
    return None

def getPaymentMethod(blockData):
    
    VALID_METHODS = {
        "dinheiro": "dinheiro",
        "pix": "pix",
        "credito": "cartao_credito",
        "cartao credito": "cartao_credito",
        "cartao de credito": "cartao_credito",
        "debito": "cartao_debito",
        "cartao debito": "cartao_debito",
        "cartao de debito": "cartao_debito"
    }

    normalizedLabel = nfe_utils.normalizeText(blockData.get("Label") or "").lower()
    normalizedValue = nfe_utils.normalizeText(blockData.get("Value") or "").lower()
    
    if (normalizedLabel in VALID_METHODS):
        return VALID_METHODS[normalizedLabel]
    elif (normalizedValue in VALID_METHODS):
        return VALID_METHODS[normalizedValue]
    
    return None

# Retorna um hashmap mais compacto, contendo apenas as informações que vamos usar
def extractBlockData(data):
    label = data.get("LabelDetection") and re.sub(r'[.:]', "", data.get("LabelDetection")["Text"]).strip()
    value = data.get("ValueDetection") and re.sub(r'[.:]', "", data.get("ValueDetection")["Text"]).strip()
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
        "CNPJ_emissor": int,
        "CNPJ_CPF_consumidor": int,
        "numero_nota_fiscal": int,
        "serie_nota_fiscal": int,
        "valor_total": float,
    }

    EXTRACT_FUNCS = {
        "nome_emissor": getValueText,
        "endereco_emissor": getValueText,
        "data_emissao": getValueText,
        "valor_total": getValueText,
        "forma_pgto": getPaymentMethod,
    }

    output = None
    
    if (DATA_TYPES.get(key)):
        label = nfe_utils.extractDigits(newData.get("Label"))
        value = nfe_utils.extractDigits(newData.get("Value"))
        output = label if label else value if value else None
    
    # Se for <str> acessamos a função correspondente para decidir se usa 'Label' ou 'Value'
    elif (key in EXTRACT_FUNCS):
        output = EXTRACT_FUNCS[key](newData)

    if (not output): return

    newData["Output"] = output

    # Insere ou atualiza os dados se forem mais confiáveis do que o existente.
    if key not in data or newData["Confidence"] > data[key]["Confidence"]:
        data[key] = newData
            

def getSummaryFields(json):
    result = []
    for value in json["ExpenseDocuments"][0]["SummaryFields"]:
        blockData = extractBlockData(value)
        result.append(blockData)

    return result

def analyzeJson(json):
    data = {}
    
    for value in json["ExpenseDocuments"][0]["SummaryFields"]:
        textType = value["Type"]["Text"]
        
        if textType.upper() not in ALLOWED_BLOCK_TYPES:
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