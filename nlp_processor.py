import re
import spacy

try:
    nlp = spacy.load("pt_core_news_sm")
    SPACY_AVAILABLE = True
except (OSError, ImportError):
    nlp = None
    SPACY_AVAILABLE = False

def nlp_extract(ocr_text: str, fields_dict: dict):
    fields = fields_dict.copy()
    
    if not ocr_text.strip():
        return fields

    # 1. CPF/CNPJ DO CONSUMIDOR
    if not fields.get("CNPJ_CPF_consumidor"):
        cpf_regex = r'\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b'
        cnpj_regex = r'\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b'
        
        if SPACY_AVAILABLE and nlp:
            doc = nlp(ocr_text)
            for sentence in doc.sents:
                sentence_text = sentence.text.lower()
                if any(palavra in sentence_text for palavra in ['consumidor', 'cpf']):
                    cpf_match = re.search(cpf_regex, sentence.text)
                    cnpj_match = re.search(cnpj_regex, sentence.text)
                    if cpf_match:
                        fields["CNPJ_CPF_consumidor"] = cpf_match.group()
                        break
                    elif cnpj_match:
                        fields["CNPJ_CPF_consumidor"] = cnpj_match.group()
                        break
        
        if not fields.get("CNPJ_CPF_consumidor"):
            cpf_match = re.search(cpf_regex, ocr_text)
            cnpj_match = re.search(cnpj_regex, ocr_text)
            if cpf_match:
                fields["CNPJ_CPF_consumidor"] = cpf_match.group()
            elif cnpj_match:
                fields["CNPJ_CPF_consumidor"] = cnpj_match.group()

    # 2. SÉRIE DA NOTA
    if not fields.get("serie_nota_fiscal"):
        series_patterns = [
            r'S[eé]rie[:\s]*([0-9]+)',
            r'SAT\s*(N[ºo]?)?\s*[:\s]*([0-9]+)',
            r'COO[:\s]*([0-9]+)',
            r'CCF[:\s]*([0-9]+)'
        ]
        for pattern in series_patterns:
            match = re.search(pattern, ocr_text, re.IGNORECASE)
            if match:
                for group_index in range(1, len(match.groups()) + 1):
                    if match.group(group_index) and match.group(group_index).isdigit():
                        fields["serie_nota_fiscal"] = match.group(group_index)
                        break
                if fields.get("serie_nota_fiscal"):
                    break

    # 3. FORMA DE PAGAMENTO
    if not fields.get("forma_pgto"):
        texto_lower = ocr_text.lower()
        if 'pix' in texto_lower:
            fields["forma_pgto"] = "pix"
        elif 'dinheiro' in texto_lower:
            fields["forma_pgto"] = "dinheiro"
        elif any(palavra in texto_lower for palavra in ['cartão crédito', 'cartao credito', 'crédito', 'credito']):
            fields["forma_pgto"] = "cartao de credito"
        elif any(palavra in texto_lower for palavra in ['cartão débito', 'cartao debito', 'débito', 'debito']):
            fields["forma_pgto"] = "cartao de debito"
        elif any(palavra in texto_lower for palavra in ['cartão', 'cartao']):
            fields["forma_pgto"] = "cartao"
        elif any(palavra in texto_lower for palavra in ['alimentação', 'ali']):
            fields["forma_pgto"] = "cartao de alimentação"
        else:
            fields["forma_pgto"] = "outros"

    # 4. NÚMERO DA NOTA FISCAL
    if not fields.get("numero_nota_fiscal"):
        nf_patterns = [
            r'Extrato\s*(?:No|N[ºo°]|Numero)?\s*[:\.]?\s*([0-9]+)',
            r'NFC[-]?e?\s*(?:No|N[ºo°]|Numero)?\s*[:\.]?\s*([0-9.]+)',
            r'Nota\s*Fiscal\s*[:\.]?\s*([0-9]+)',
            r'Cupom\s*Fiscal\s*[:\.]?\s*([0-9]+)',
            r'N[ºo°]?\s*[:\.]?\s*([0-9]+)',
            r'Numero\s*[:\.]?\s*([0-9]+)'
        ]
        for pattern in nf_patterns:
            match = re.search(pattern, ocr_text, re.IGNORECASE)
            if match:
                fields["numero_nota_fiscal"] = match.group(1)
                break

    # 5. DATA DE EMISSÃO
    if not fields.get("data_emissao"):
        data_regex = r'\b(\d{1,2}/\d{1,2}/\d{4})\b'
        match = re.search(data_regex, ocr_text)
        if match:
            fields["data_emissao"] = match.group(1)

    return fields