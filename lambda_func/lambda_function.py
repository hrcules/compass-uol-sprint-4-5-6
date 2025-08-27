import json
import boto3
import re
from datetime import datetime

# Clientes AWS
s3 = boto3.client('s3')
textract = boto3.client('textract')

def lambda_handler(event, context):
    """
    Função Lambda que processa notas fiscais no S3:
    1. Usa Textract para extrair dados da NF
    2. Move a NF para pasta baseada na forma de pagamento
    """
    
    try:
        # Extrai informações do evento S3
        bucket = event['Records'][0]['s3']['bucket']['name']
        key = event['Records'][0]['s3']['object']['key']
        
        print(f"Processando arquivo: {bucket}/{key}")
        
        # Chama Textract para analisar o documento
        response = textract.detect_document_text(
            Document={
                'S3Object': {
                    'Bucket': bucket,
                    'Name': key
                }
            }
        )
        
        # Extrai o texto de todos os blocos
        text_lines = []
        for block in response['Blocks']:
            if block['BlockType'] == 'LINE':
                text_lines.append(block['Text'])
        
        # Junta todo o texto
        full_text = ' '.join(text_lines)
        print(f"Texto extraído: {full_text[:500]}...")  # Log dos primeiros 500 chars
        
        # Extrai informações específicas da NF
        nf_data = extract_nf_data(full_text)
        
        # Determina a pasta de destino baseada na forma de pagamento
        forma_pgto = nf_data.get('forma_pgto', 'outros').lower()
        if 'dinheiro' in forma_pgto or 'pix' in forma_pgto:
            destination_folder = 'dinheiropix'
        else:
            destination_folder = 'outros'
        
        # Move o arquivo para a pasta apropriada
        new_key = f"{destination_folder}/{key.split('/')[-1]}"
        
        # Copia o arquivo para o novo local
        s3.copy_object(
            Bucket=bucket,
            CopySource={'Bucket': bucket, 'Key': key},
            Key=new_key
        )
        
        # Remove o arquivo original
        s3.delete_object(Bucket=bucket, Key=key)
        
        # Salva os dados extraídos como JSON
        json_key = new_key.replace('.jpg', '.json').replace('.png', '.json').replace('.pdf', '.json')
        s3.put_object(
            Bucket=bucket,
            Key=json_key,
            Body=json.dumps(nf_data, ensure_ascii=False, indent=2),
            ContentType='application/json'
        )
        
        print(f"Arquivo movido para: {bucket}/{new_key}")
        print(f"JSON salvo em: {bucket}/{json_key}")
        print(f"Dados extraídos: {json.dumps(nf_data, ensure_ascii=False)}")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'NF processada com sucesso',
                'original_key': key,
                'new_key': new_key,
                'json_key': json_key,
                'extracted_data': nf_data
            }, ensure_ascii=False)
        }
        
    except Exception as e:
        print(f"Erro ao processar NF: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e)
            })
        }

def extract_nf_data(text):
    """
    Extrai dados específicos da nota fiscal usando regex e padrões comuns
    """
    nf_data = {
        "nome_emissor": "",
        "CNPJ_emissor": "",
        "endereco_emissor": "",
        "CNPJ_CPF_consumidor": "",
        "data_emissao": "",
        "numero_nota_fiscal": "",
        "serie_nota_fiscal": "",
        "valor_total": "",
        "forma_pgto": ""
    }
    
    # Normaliza o texto (maiúscula e remove espaços extras)
    text_normalized = re.sub(r'\s+', ' ', text.upper())
    
    # CNPJ do emissor (primeiro CNPJ encontrado, geralmente do emissor)
    cnpj_pattern = r'(\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2})'
    cnpjs = re.findall(cnpj_pattern, text_normalized)
    if cnpjs:
        nf_data["CNPJ_emissor"] = format_cnpj(cnpjs[0])
        if len(cnpjs) > 1:
            nf_data["CNPJ_CPF_consumidor"] = format_cnpj(cnpjs[1])
    
    # CPF do consumidor
    cpf_pattern = r'(\d{3}\.?\d{3}\.?\d{3}-?\d{2})'
    cpfs = re.findall(cpf_pattern, text_normalized)
    if cpfs and not nf_data["CNPJ_CPF_consumidor"]:
        nf_data["CNPJ_CPF_consumidor"] = format_cpf(cpfs[0])
    
    # Data de emissão
    date_patterns = [
        r'(\d{2}/\d{2}/\d{4})',
        r'(\d{2}-\d{2}-\d{4})',
        r'(\d{4}-\d{2}-\d{2})'
    ]
    for pattern in date_patterns:
        dates = re.findall(pattern, text_normalized)
        if dates:
            nf_data["data_emissao"] = format_date(dates[0])
            break
    
    # Número da nota fiscal
    nf_patterns = [
        r'N[UÚ]MERO\s*:?\s*(\d+)',
        r'NF[CE]?\s*N[UÚ]MERO\s*:?\s*(\d+)',
        r'NOTA\s*FISCAL\s*N[UÚ]MERO\s*:?\s*(\d+)',
        r'N[UÚ]MERO\s*DA\s*NOTA\s*:?\s*(\d+)'
    ]
    for pattern in nf_patterns:
        matches = re.findall(pattern, text_normalized)
        if matches:
            nf_data["numero_nota_fiscal"] = matches[0]
            break
    
    # Série da nota fiscal
    serie_patterns = [
        r'S[EÉ]RIE\s*:?\s*(\d+)',
        r'S[EÉ]RIE\s*N[UÚ]MERO\s*:?\s*(\d+)'
    ]
    for pattern in serie_patterns:
        matches = re.findall(pattern, text_normalized)
        if matches:
            nf_data["serie_nota_fiscal"] = matches[0]
            break
    
    # Valor total
    valor_patterns = [
        r'TOTAL\s*:?\s*R?\$?\s*(\d+[,.]?\d*)',
        r'VALOR\s*TOTAL\s*:?\s*R?\$?\s*(\d+[,.]?\d*)',
        r'TOTAL\s*GERAL\s*:?\s*R?\$?\s*(\d+[,.]?\d*)'
    ]
    for pattern in valor_patterns:
        matches = re.findall(pattern, text_normalized)
        if matches:
            nf_data["valor_total"] = format_currency(matches[-1])  # Pega o último (mais provável de ser o total final)
            break
    
    # Forma de pagamento
    if 'DINHEIRO' in text_normalized:
        nf_data["forma_pgto"] = "dinheiro"
    elif 'PIX' in text_normalized:
        nf_data["forma_pgto"] = "pix"
    elif any(word in text_normalized for word in ['CARTAO', 'CARTÃO', 'CREDITO', 'CRÉDITO', 'DEBITO', 'DÉBITO']):
        nf_data["forma_pgto"] = "cartao"
    else:
        nf_data["forma_pgto"] = "outros"
    
    # Nome do emissor (primeira linha que não seja CNPJ/CPF/números)
    lines = text.split('\n')
    for line in lines[:5]:  # Verifica as primeiras 5 linhas
        line_clean = line.strip()
        if (len(line_clean) > 5 and 
            not re.match(r'^\d+[.,]\d+', line_clean) and  # Não é número
            not re.match(r'^\d{2}[./]\d{2}[./]\d{4}', line_clean) and  # Não é data
            'CNPJ' not in line_clean.upper() and
            'CPF' not in line_clean.upper()):
            nf_data["nome_emissor"] = line_clean[:50]  # Limita a 50 chars
            break
    
    # Endereço (procura por padrões de endereço)
    endereco_patterns = [
        r'(RUA|AVENIDA|AV|ALAMEDA|PRAÇA).+?(\d{5}-?\d{3})',
        r'([A-ZÁÊÔÇ\s]+,\s*\d+.*?CEP[\s:]*\d{5}-?\d{3})'
    ]
    for pattern in endereco_patterns:
        matches = re.findall(pattern, text_normalized, re.DOTALL)
        if matches:
            nf_data["endereco_emissor"] = matches[0] if isinstance(matches[0], str) else ' '.join(matches[0])[:100]
            break
    
    return nf_data

def format_cnpj(cnpj):
    """Formata CNPJ no padrão XX.XXX.XXX/XXXX-XX"""
    numbers = re.sub(r'\D', '', cnpj)
    if len(numbers) == 14:
        return f"{numbers[:2]}.{numbers[2:5]}.{numbers[5:8]}/{numbers[8:12]}-{numbers[12:14]}"
    return cnpj

def format_cpf(cpf):
    """Formata CPF no padrão XXX.XXX.XXX-XX"""
    numbers = re.sub(r'\D', '', cpf)
    if len(numbers) == 11:
        return f"{numbers[:3]}.{numbers[3:6]}.{numbers[6:9]}-{numbers[9:11]}"
    return cpf

def format_date(date_str):
    """Formata data no padrão DD/MM/AAAA"""
    if '/' in date_str and len(date_str) == 10:
        return date_str
    elif '-' in date_str:
        parts = date_str.split('-')
        if len(parts[0]) == 4:  # AAAA-MM-DD
            return f"{parts[2]}/{parts[1]}/{parts[0]}"
        else:  # DD-MM-AAAA
            return date_str.replace('-', '/')
    return date_str

def format_currency(value_str):
    """Formata valor monetário"""
    # Remove caracteres não numéricos exceto vírgula e ponto
    cleaned = re.sub(r'[^\d,.]', '', value_str)
    # Substitui vírgula por ponto se for separador decimal
    if ',' in cleaned and '.' not in cleaned:
        cleaned = cleaned.replace(',', '.')
    elif ',' in cleaned and '.' in cleaned:
        # Se tem ambos, vírgula é separador de milhares
        cleaned = cleaned.replace(',', '')
    
    try:
        float_val = float(cleaned)
        return f"{float_val:.2f}"
    except ValueError:
        return cleaned