import re

def extractDigits(text):
    return ''.join(filter(str.isdigit, text or ""))

def extractFloat(text):
    return ''.join(char for char in (text or "") if char.isdigit() or char in ",.").replace(",", ".")

def toInteger(str):
    try:
        return int(str)
    except ValueError:
        return None

def toFloat(str):
    try:
        return float(str)
    except ValueError:
        return None

def inferDecimal(value):
    if not value.isdigit():
        return value

    return f"{value[:-2]},{value[-2:]}"

def applyMask(key, input):
    DATA_MASK_REGEX = {
        "CNPJ_emissor": r'(\d{2})(\d{3})(\d{3})(\d{4})(\d{2})',
        "CNPJ_CPF_consumidor": r'(\d{3})(\d{3})(\d{3})(\d{2})'
    }

    if key not in DATA_MASK_REGEX:
        return input

    mask = DATA_MASK_REGEX[key]
    
    if key == "CNPJ_emissor":
        return re.sub(mask, r'\1.\2.\3/\4-\5', input)
    elif key == "CNPJ_CPF_consumidor":
        return re.sub(mask, r'\1.\2.\3-\4', input)