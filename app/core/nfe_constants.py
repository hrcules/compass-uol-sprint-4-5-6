# <BLOCKTYPE/LABEL>: <name>
# Associação do dado baseado no tipo/label do bloco
DATA_GUIDE = {
    "VENDOR_NAME": "nome_emissor",
    "CNPJ": "CNPJ_emissor",
    "VENDOR_ADDRESS": "endereco_emissor",
    "ADDRESS": "endereco_emissor",
    "CPF/CNPJ DO CONSUMIDOR": "CNPJ_CPF_consumidor",
    "CPF/CNPJ CONSUMIDOR": "CNPJ_CPF_consumidor",
    "CPF": "CNPJ_CPF_consumidor",
    "INVOICE_RECEIPT_DATE": "data_emissao",
    "EXTRATO": "numero_nota_fiscal",
    "EXTRATO N": "numero_nota_fiscal",
    "EXTRATO NO": "numero_nota_fiscal",
    "EXTRATO N°": "numero_nota_fiscal",
    "NUMERO": "numero_nota_fiscal",
    "SAT": "serie_nota_fiscal",
    "SAT N": "serie_nota_fiscal",
    "SAT NO": "serie_nota_fiscal",
    "SAT N°": "serie_nota_fiscal",
    "TOTAL": "valor_total",
    "AMOUNT_PAID": "forma_pgto",
}

# <BLOCKTYPE>: [LABELDETECTION ...]
# Algumas variações existentes para aquele tipo de bloco
ALLOWED_LABEL_PATTERNS = {
    "INVOICE_RECEIPT_ID": [
        "extrato",
        "extrato n",
        "extrato n°",
        "extrato no",
        "sat",
        "sat n",
        "sat n°",
        "sat no",
        "numero",
    ],
    "OTHER": [
        "cnpj",
        "cpf/cnpj do consumidor",
        "cpf/cnpj consumidor",
        "cpf",
        "sat no",
        "extrato n°",
        "extrato no",
        "sat n°",
        "sat no",
        "numero",
    ],
}

ALLOWED_BLOCK_TYPES = [
    "OTHER",
    "VENDOR_NAME",
    "ADDRESS",
    "VENDOR_ADDRESS",
    "INVOICE_RECEIPT_ID",
    "INVOICE_RECEIPT_DATE",
    "TOTAL",
    "AMOUNT_PAID",
]
