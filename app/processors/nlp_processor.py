import app.core.nfe_utils as nfe_utils
from app.core.nfe_constants import DATA_GUIDE, ALLOWED_LABEL_PATTERNS, ALLOWED_BLOCK_TYPES
import re

def get_label_text(blockData):
    if (blockData.get("Label") is not None):
        return blockData["Label"].replace("\n", "")
    return None

def get_value_text(blockData):
    if (blockData.get("Value") is not None):
        return blockData["Value"].replace("\n", "")
    return None

def get_payment_method(blockData):
    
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

    normalized_label = nfe_utils.normalize_text(blockData.get("Label") or "").lower()
    normalized_value = nfe_utils.normalize_text(blockData.get("Value") or "").lower()
    
    if (normalized_label in VALID_METHODS):
        return VALID_METHODS[normalized_label]
    elif (normalized_value in VALID_METHODS):
        return VALID_METHODS[normalized_value]
    
    return None

# Retorna um hashmap mais compacto, contendo apenas os campos essenciais.
def extract_block_data(data):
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
def update_data(key, newData, data):
    NUMBER_FIELDS = {
        "CNPJ_emissor": int,
        "CNPJ_CPF_consumidor": int,
        "numero_nota_fiscal": int,
        "serie_nota_fiscal": int,
        "valor_total": float,
    }

    EXTRACT_FUNCS = {
        "nome_emissor": get_value_text,
        "endereco_emissor": get_value_text,
        "data_emissao": get_value_text,
        "valor_total": get_value_text,
        "forma_pgto": get_payment_method,
    }

    output = None
    
    if (NUMBER_FIELDS.get(key)):
        label = nfe_utils.extract_digits(newData.get("Label"))
        value = nfe_utils.extract_digits(newData.get("Value"))
        output = label if label else value if value else None
    
    # Se for <str> acessamos a função correspondente para extrair o valor necessário
    elif (key in EXTRACT_FUNCS):
        output = EXTRACT_FUNCS[key](newData)

    if (not output): return

    newData["Output"] = output

    # Insere ou atualiza os dados se forem mais confiáveis do que o existente.
    if key not in data or newData["Confidence"] > data[key]["Confidence"]:
        data[key] = newData
            

def get_summary_fields(json):
    result = []
    for value in json["ExpenseDocuments"][0]["SummaryFields"]:
        blockData = extract_block_data(value)
        result.append(blockData)

    return result

def nlp_extract_data(json):
    blocks = get_summary_fields(json)
    data = {}
    
    for blockData in blocks:
        blockType = blockData["Type"]

        if blockType not in ALLOWED_BLOCK_TYPES:
            continue

        label_lower = blockData.get("Label") and blockData["Label"].lower()
        label_upper = blockData.get("Label") and blockData["Label"].upper()
        
        if (blockType == "OTHER"):
            if (label_lower in ALLOWED_LABEL_PATTERNS["OTHER"] and DATA_GUIDE.get(label_upper)):
                update_data(DATA_GUIDE[label_upper], blockData, data)
        
        else:
            if (ALLOWED_LABEL_PATTERNS.get(blockType) and label_lower in ALLOWED_LABEL_PATTERNS[blockType]):
                update_data(DATA_GUIDE[label_upper], blockData, data)
            elif (DATA_GUIDE.get(blockType)):
                update_data(DATA_GUIDE[blockType], blockData, data)
    
    return data