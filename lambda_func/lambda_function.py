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
    Extrai dados específicos da nota fiscal usando regex e padrões melhorados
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
    
    # Separa o texto em linhas para análise contextual
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    text_normalized = re.sub(r'\s+', ' ', text.upper())
    
    # 1. NOME EMISSOR - primeira string da NF (fica no cabeçalho)
    nome_emissor = extract_nome_emissor(lines)
    if nome_emissor:
        nf_data["nome_emissor"] = nome_emissor
    
    # 2. CNPJ EMISSOR - pode continuar igual (primeiro CNPJ encontrado)
    cnpj_pattern = r'(\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2})'
    cnpjs = re.findall(cnpj_pattern, text_normalized)
    if cnpjs:
        nf_data["CNPJ_emissor"] = format_cnpj(cnpjs[0])
    
    # 3. ENDEREÇO EMISSOR - procura linhas que precedem RUA/AVENIDA/AV
    endereco_emissor = extract_endereco_emissor(lines)
    if endereco_emissor:
        nf_data["endereco_emissor"] = endereco_emissor
    
    # 4. CNPJ/CPF CONSUMIDOR - procura "Consumidor não informado" ou segundo CNPJ/CPF
    consumidor = extract_consumidor(lines, text_normalized)
    if consumidor:
        nf_data["CNPJ_CPF_consumidor"] = consumidor
    
    # 5. DATA EMISSÃO - normalmente única data na NF
    data_emissao = extract_data_emissao(text_normalized)
    if data_emissao:
        nf_data["data_emissao"] = data_emissao
    
    # 6. NÚMERO NOTA FISCAL - precede "nº" ou "nfc-e"
    numero_nf = extract_numero_nota_fiscal(lines, text_normalized)
    if numero_nf:
        nf_data["numero_nota_fiscal"] = numero_nf
    
    # 7. SÉRIE NOTA FISCAL - precede "serie"
    serie_nf = extract_serie_nota_fiscal(lines, text_normalized)
    if serie_nf:
        nf_data["serie_nota_fiscal"] = serie_nf
    
    # 8. VALOR TOTAL - vem abaixo do nome "valor pago"
    valor_total = extract_valor_total(lines, text_normalized)
    if valor_total:
        nf_data["valor_total"] = valor_total
    
    # 9. FORMA PAGAMENTO - vem abaixo de "forma pagamento"
    forma_pgto = extract_forma_pagamento(lines, text_normalized)
    if forma_pgto:
        nf_data["forma_pgto"] = forma_pgto
    
    return nf_data

def extract_nome_emissor(lines):
    """
    Extrai o nome do emissor - normalmente é a primeira string da NF no cabeçalho
    """
    for i, line in enumerate(lines[:8]):  # Verifica as primeiras 8 linhas
        line_upper = line.upper()
        # Pula linhas que claramente não são nome do emissor
        if (len(line) > 3 and 
            not re.match(r'^\d+[.,]\d+', line) and  # Não é número
            not re.match(r'^\d{2}[./]\d{2}[./]\d{4}', line) and  # Não é data
            'CNPJ' not in line_upper and
            'CPF' not in line_upper and
            'NFC' not in line_upper and
            'NOTA' not in line_upper and
            'FISCAL' not in line_upper and
            'CUPOM' not in line_upper and
            not re.match(r'^\d+$', line.strip()) and  # Não é só números
            len(line.strip()) > 5):  # Tem tamanho mínimo
            return line.strip()[:80]  # Limita a 80 chars
    return ""

def extract_endereco_emissor(lines):
    """
    Extrai o endereço do emissor - normalmente precede RUA/AVENIDA/AV etc
    """
    for i, line in enumerate(lines):
        line_upper = line.upper()
        # Procura por indicadores de endereço
        if any(word in line_upper for word in ['RUA', 'AVENIDA', 'AV.', 'ALAMEDA', 'PRAÇA', 'TRAVESSA', 'ESTRADA']):
            # Pode ser a própria linha ou as próximas linhas
            endereco_parts = [line]
            # Adiciona próximas linhas que podem ser parte do endereço
            for j in range(i + 1, min(i + 3, len(lines))):
                next_line = lines[j].upper()
                if (any(word in next_line for word in ['CEP', 'BAIRRO', 'CIDADE']) or
                    re.search(r'\d{5}-?\d{3}', next_line)):  # CEP
                    endereco_parts.append(lines[j])
                elif len(lines[j].strip()) < 5:  # Linha muito curta, para
                    break
            return ' '.join(endereco_parts)[:150]  # Limita a 150 chars
    return ""

def extract_consumidor(lines, text_normalized):
    """
    Extrai CNPJ/CPF do consumidor - procura "Consumidor não informado" ou segundo documento
    """
    # Primeiro verifica se tem "consumidor não informado"
    if 'CONSUMIDOR' in text_normalized and 'INFORMADO' in text_normalized:
        return "Consumidor não informado"
    
    # Procura por CNPJ/CPF do consumidor (geralmente vem depois do emissor)
    cnpj_pattern = r'(\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2})'
    cpf_pattern = r'(\d{3}\.?\d{3}\.?\d{3}-?\d{2})'
    
    # Coleta todos os documentos
    cnpjs = re.findall(cnpj_pattern, text_normalized)
    cpfs = re.findall(cpf_pattern, text_normalized)
    
    # Se tem mais de um CNPJ, o segundo é do consumidor
    if len(cnpjs) > 1:
        return format_cnpj(cnpjs[1])
    
    # Se tem CPF, provavelmente é do consumidor
    if cpfs:
        return format_cpf(cpfs[0])
    
    return ""

def extract_data_emissao(text_normalized):
    """
    Extrai a data de emissão - normalmente única data na NF
    """
    date_patterns = [
        r'(\d{2}/\d{2}/\d{4})',
        r'(\d{2}-\d{2}-\d{4})',
        r'(\d{4}-\d{2}-\d{2})',
        r'(\d{1,2}/\d{1,2}/\d{4})'
    ]
    
    for pattern in date_patterns:
        dates = re.findall(pattern, text_normalized)
        if dates:
            # Retorna a primeira data válida encontrada
            for date in dates:
                try:
                    # Valida se é uma data real
                    if validate_date(date):
                        return format_date(date)
                except:
                    continue
    return ""

def extract_numero_nota_fiscal(lines, text_normalized):
    """
    Extrai o número da nota fiscal - normalmente precede "nº" ou "nfc-e"
    """
    # Padrões melhorados para número da NF
    nf_patterns = [
        r'N[OÚ°]\s*:?\s*(\d+)',
        r'NFC-?E\s*N[OÚ°]\s*:?\s*(\d+)',
        r'N[OÚ°]?\s*(\d{6,9})',  # Números grandes (6-9 dígitos)
        r'N[UÚ]MERO\s*:?\s*(\d+)',
        r'NOTA\s*FISCAL\s*N[OÚ°]\s*:?\s*(\d+)'
    ]
    
    for pattern in nf_patterns:
        matches = re.findall(pattern, text_normalized)
        if matches:
            # Filtra números muito pequenos ou muito grandes
            for match in matches:
                if 100000 <= int(match) <= 999999999:  # Faixa típica de NF
                    return match
    
    # Busca contextual linha por linha
    for line in lines:
        line_upper = line.upper()
        if 'N°' in line_upper or 'NFC' in line_upper:
            numbers = re.findall(r'\d{6,9}', line)
            if numbers:
                return numbers[0]
    
    return ""

def extract_serie_nota_fiscal(lines, text_normalized):
    """
    Extrai a série da nota fiscal - precede "serie"
    """
    serie_patterns = [
        r'S[EÉ]RIE\s*:?\s*(\d+)',
        r'S[EÉ]RIE\s*N[OÚ°]\s*:?\s*(\d+)',
        r'S[EÉ]RIE\s*(\d{1,3})'
    ]
    
    for pattern in serie_patterns:
        matches = re.findall(pattern, text_normalized)
        if matches:
            # Séries são geralmente números pequenos (1-999)
            for match in matches:
                if 1 <= int(match) <= 999:
                    return match
    
    return ""

def extract_valor_total(lines, text_normalized):
    """
    Extrai o valor total - vem abaixo do nome "valor pago"
    """
    # Primeiro procura por contexto de "valor pago"
    for i, line in enumerate(lines):
        line_upper = line.upper()
        if 'VALOR' in line_upper and 'PAGO' in line_upper:
            # Procura valor nas próximas linhas
            for j in range(i, min(i + 3, len(lines))):
                valor_line = lines[j]
                valor_match = re.search(r'R?\$?\s*(\d+[,.]?\d*)', valor_line)
                if valor_match:
                    return format_currency(valor_match.group(1))
    
    # Padrões gerais para valor total
    valor_patterns = [
        r'TOTAL\s*:?\s*R?\$?\s*(\d+[,.]?\d*)',
        r'VALOR\s*TOTAL\s*:?\s*R?\$?\s*(\d+[,.]?\d*)',
        r'TOTAL\s*GERAL\s*:?\s*R?\$?\s*(\d+[,.]?\d*)',
        r'VALOR\s*PAGO\s*:?\s*R?\$?\s*(\d+[,.]?\d*)'
    ]
    
    for pattern in valor_patterns:
        matches = re.findall(pattern, text_normalized)
        if matches:
            # Pega o último valor (mais provável de ser o total final)
            return format_currency(matches[-1])
    
    return ""

def extract_forma_pagamento(lines, text_normalized):
    """
    Extrai a forma de pagamento - vem abaixo de "forma pagamento"
    """
    # Primeiro procura por contexto específico
    for i, line in enumerate(lines):
        line_upper = line.upper()
        if 'FORMA' in line_upper and ('PAGAMENTO' in line_upper or 'PGTO' in line_upper):
            # Procura forma de pagamento nas próximas linhas
            for j in range(i, min(i + 3, len(lines))):
                pgto_line = lines[j].upper()
                if 'DINHEIRO' in pgto_line:
                    return "dinheiro"
                elif 'PIX' in pgto_line:
                    return "pix"
                elif any(word in pgto_line for word in ['CARTAO', 'CARTÃO', 'CREDITO', 'CRÉDITO', 'DEBITO', 'DÉBITO']):
                    return "cartao"
    
    # Busca geral no texto
    if 'DINHEIRO' in text_normalized:
        return "dinheiro"
    elif 'PIX' in text_normalized:
        return "pix"
    elif any(word in text_normalized for word in ['CARTAO', 'CARTÃO', 'CREDITO', 'CRÉDITO', 'DEBITO', 'DÉBITO']):
        return "cartao"
    
    return "outros"

def validate_date(date_str):
    """
    Valida se uma string representa uma data válida
    """
    try:
        if '/' in date_str:
            parts = date_str.split('/')
        elif '-' in date_str:
            parts = date_str.split('-')
        else:
            return False
        
        if len(parts) != 3:
            return False
        
        if len(parts[0]) == 4:  # YYYY-MM-DD
            year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
        else:  # DD/MM/YYYY
            day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
        
        # Validação básica
        if year < 2000 or year > 2030:  # Faixa razoável para NFs
            return False
        if month < 1 or month > 12:
            return False
        if day < 1 or day > 31:
            return False
        
        return True
    except:
        return False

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