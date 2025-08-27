#!/usr/bin/env python3
"""
Script para verificar e configurar o trigger S3 → Lambda
"""

import boto3
import json
from dotenv import load_dotenv
import os

# Carrega configurações do .env
load_dotenv()

AWS_PROFILE = os.getenv("AWS_PROFILE", "default")
BUCKET_NAME = os.getenv("BUCKET_NAME")
REGION = os.getenv("REGION", "us-east-1")
LAMBDA_FUNCTION_NAME = os.getenv("LAMBDA_FUNCTION_NAME")

def check_trigger_exists():
    """Verifica se o trigger S3 → Lambda já existe"""
    
    print("🔍 VERIFICANDO TRIGGER S3 → LAMBDA")
    print("=" * 50)
    
    try:
        session = boto3.Session(profile_name=AWS_PROFILE)
        s3 = session.client('s3', region_name=REGION)
        lambda_client = session.client('lambda', region_name=REGION)
        
        # Verifica configuração do bucket
        print(f"📁 Verificando configuração do bucket: {BUCKET_NAME}")
        
        try:
            response = s3.get_bucket_notification_configuration(Bucket=BUCKET_NAME)
            
            lambda_configs = response.get('LambdaFunctionConfigurations', [])
            
            if lambda_configs:
                print(f"✅ Encontrados {len(lambda_configs)} trigger(s) Lambda:")
                for i, config in enumerate(lambda_configs, 1):
                    arn = config.get('LambdaFunctionArn', 'N/A')
                    events = ', '.join(config.get('Events', []))
                    print(f"   {i}. ARN: {arn}")
                    print(f"      Eventos: {events}")
                    
                    # Verifica se é nossa função
                    if LAMBDA_FUNCTION_NAME in arn:
                        print(f"   ✅ Trigger para '{LAMBDA_FUNCTION_NAME}' encontrado!")
                        return True
                
                print(f"⚠️ Nenhum trigger encontrado para a função '{LAMBDA_FUNCTION_NAME}'")
                return False
            else:
                print("❌ Nenhum trigger Lambda configurado no bucket")
                return False
                
        except Exception as e:
            if 'NoSuchConfiguration' in str(e):
                print("❌ Bucket não tem configurações de notificação")
            else:
                print(f"❌ Erro ao verificar configuração: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao conectar AWS: {e}")
        return False

def get_lambda_arn():
    """Obtém o ARN da função Lambda"""
    try:
        session = boto3.Session(profile_name=AWS_PROFILE)
        lambda_client = session.client('lambda', region_name=REGION)
        
        response = lambda_client.get_function(FunctionName=LAMBDA_FUNCTION_NAME)
        arn = response['Configuration']['FunctionArn']
        print(f"📋 ARN da Lambda: {arn}")
        return arn
    except Exception as e:
        print(f"❌ Erro ao obter ARN da Lambda: {e}")
        return None

def create_trigger():
    """Cria o trigger S3 → Lambda"""
    
    print(f"\n🔧 CONFIGURANDO TRIGGER S3 → LAMBDA")
    print("=" * 50)
    
    try:
        session = boto3.Session(profile_name=AWS_PROFILE)
        s3 = session.client('s3', region_name=REGION)
        lambda_client = session.client('lambda', region_name=REGION)
        
        # 1. Obter ARN da Lambda
        lambda_arn = get_lambda_arn()
        if not lambda_arn:
            return False
        
        # 2. Dar permissão para S3 invocar a Lambda
        print("\n🔐 Configurando permissões...")
        
        try:
            lambda_client.add_permission(
                FunctionName=LAMBDA_FUNCTION_NAME,
                StatementId='s3-trigger-permission',
                Action='lambda:InvokeFunction',
                Principal='s3.amazonaws.com',
                SourceArn=f'arn:aws:s3:::{BUCKET_NAME}'
            )
            print("✅ Permissão S3 → Lambda adicionada")
        except Exception as e:
            if 'ResourceConflictException' in str(e):
                print("ℹ️ Permissão já existe")
            else:
                print(f"⚠️ Erro ao adicionar permissão: {e}")
        
        # 3. Configurar notification no bucket
        print("\n📡 Configurando notificação no bucket...")
        
        notification_config = {
            'LambdaFunctionConfigurations': [
                {
                    'Id': 'nf-processor-trigger',
                    'LambdaFunctionArn': lambda_arn,
                    'Events': ['s3:ObjectCreated:*'],
                    'Filter': {
                        'Key': {
                            'FilterRules': [
                                {
                                    'Name': 'suffix',
                                    'Value': '.jpg'
                                }
                            ]
                        }
                    }
                }
            ]
        }
        
        s3.put_bucket_notification_configuration(
            Bucket=BUCKET_NAME,
            NotificationConfiguration=notification_config
        )
        
        print("✅ Trigger S3 → Lambda configurado com sucesso!")
        print(f"📋 Configuração:")
        print(f"   Bucket: {BUCKET_NAME}")
        print(f"   Lambda: {LAMBDA_FUNCTION_NAME}")
        print(f"   Eventos: s3:ObjectCreated:*")
        print(f"   Filtro: arquivos .jpg")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro ao configurar trigger: {e}")
        return False

def show_commands():
    """Mostra comandos AWS CLI para configurar manualmente"""
    
    print(f"\n📋 COMANDOS AWS CLI ALTERNATIVOS")
    print("=" * 50)
    
    print("Se preferir configurar via AWS CLI:")
    print()
    
    # Comando para adicionar permissão
    print("1. Adicionar permissão:")
    print(f"""aws lambda add-permission \\
  --function-name {LAMBDA_FUNCTION_NAME} \\
  --statement-id s3-trigger-permission \\
  --action lambda:InvokeFunction \\
  --principal s3.amazonaws.com \\
  --source-arn arn:aws:s3:::{BUCKET_NAME} \\
  --profile {AWS_PROFILE}""")
    
    print("\n2. Criar arquivo de configuração (trigger-config.json):")
    config = {
        "LambdaFunctionConfigurations": [
            {
                "Id": "nf-processor-trigger",
                "LambdaFunctionArn": f"arn:aws:lambda:{REGION}:ACCOUNT-ID:function:{LAMBDA_FUNCTION_NAME}",
                "Events": ["s3:ObjectCreated:*"],
                "Filter": {
                    "Key": {
                        "FilterRules": [
                            {
                                "Name": "suffix",
                                "Value": ".jpg"
                            }
                        ]
                    }
                }
            }
        ]
    }
    print(json.dumps(config, indent=2))
    
    print("\n3. Aplicar configuração:")
    print(f"""aws s3api put-bucket-notification-configuration \\
  --bucket {BUCKET_NAME} \\
  --notification-configuration file://trigger-config.json \\
  --profile {AWS_PROFILE}""")

def main():
    """Função principal"""
    
    print("🔧 CONFIGURADOR DE TRIGGER S3 → LAMBDA")
    print("=" * 60)
    print(f"Bucket: {BUCKET_NAME}")
    print(f"Lambda: {LAMBDA_FUNCTION_NAME}")
    print(f"Profile: {AWS_PROFILE}")
    print("=" * 60)
    
    # Verifica se já existe
    trigger_exists = check_trigger_exists()
    
    if trigger_exists:
        print("\n🎉 Trigger já está configurado corretamente!")
        print("✅ Sua Lambda deveria ser ativada quando arquivos .jpg forem enviados ao bucket")
        return True
    
    # Pergunta se quer configurar
    print(f"\n❓ Trigger S3 → Lambda não encontrado.")
    response = input("Deseja configurar agora? (s/n): ").lower().strip()
    
    if response in ['s', 'sim', 'y', 'yes']:
        success = create_trigger()
        if success:
            print("\n🎉 Configuração concluída!")
            print("✅ Agora teste novamente o upload da NF")
        return success
    else:
        print("\n📋 Configuração manual:")
        show_commands()
        return False

if __name__ == "__main__":
    main()
