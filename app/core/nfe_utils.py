import re
import unicodedata

def extract_digits(text):
    return ''.join(filter(str.isdigit, text or ""))

def normalize_text(text):
    normalized = unicodedata.normalize('NFD', text)
    normalized = ''.join(c for c in normalized if unicodedata.category(c) != 'Mn')
    
    filteredText = re.sub(r'[^a-zA-Z ]+', '', normalized)
    
    return filteredText

def apply_mask(key, input):
    DATA_MASK_REGEX = {
        "CNPJ_emissor": (r'^(\d{2})(\d{3})(\d{3})(\d{4})(\d{2})$', r'\1.\2.\3/\4-\5'),
        "CNPJ_CPF_consumidor": (r'^(\d{3})(\d{3})(\d{3})(\d{2})$', r'\1.\2.\3-\4'),
        "valor_total": (r'^(\d+)(\d{2})$', r'\1.\2')
    }

    if (key in ["CNPJ_emissor", "CNPJ_CPF_consumidor", "valor_total", "serie_nota_fiscal", "numero_nota_fiscal"]):
        input = re.sub(r'\D', '', input)
        originalInput = input

    if key in DATA_MASK_REGEX:
        pattern, replace = DATA_MASK_REGEX[key]
        originalInput = input

        expectedLengths = {
            "CNPJ_emissor": 14,
            "CNPJ_CPF_consumidor": 11,
            "valor_total": None
        }

        if (expectedLengths.get(key) and len(input) != expectedLengths[key]):
            input = input[:expectedLengths.get(key)]

        masked = re.sub(pattern, replace, input)

        # Checa se conseguiu aplicar a máscara
        return "" if masked == originalInput else masked

    return input