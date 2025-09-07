import boto3
import json
import random
import subprocess
import sys
import os

def setup_complete():
    print("[SETUP] Iniciando setup completo do Processador de Notas Fiscais...")
    
    
    print("\n[CONFIG] Para melhor extracão de dados, configure a API do Gemini:")
    print("1. Acesse: https://aistudio.google.com/app/apikey")
    print("2. Crie uma chave gratuita")
    gemini_key = input("3. Cole sua chave aqui (ou pressione Enter para pular): ").strip()
    
    if not gemini_key:
        gemini_key = "YOUR_GEMINI_API_KEY_HERE"
        print("   [AVISO] Sem Gemini - usará apenas spaCy para extração")
    else:
        print("   [OK] Chave do Gemini configurada")
    

    print("\n[BUCKET] Criando bucket principal...")
    s3_client = boto3.client('s3')
    random_suffix = random.randint(100000000, 999999999)
    bucket_name = f"processador-nf-{random_suffix}"
    
    try:
        s3_client.create_bucket(Bucket=bucket_name)
        print(f"   [OK] Bucket criado: {bucket_name}")
        

        folders = ['temp/', 'NF/Dinheiro/', 'NF/Outros/', 'etc/']
        for folder in folders:
            s3_client.put_object(Bucket=bucket_name, Key=folder)
        print("   [OK] Estrutura de pastas criada")
        

        config = {
            "bucket_name": bucket_name,
            "created_at": "2025-01-07",
            "project": "processador-nf-squad3"
        }
        s3_client.put_object(
            Bucket=bucket_name, 
            Key='etc/config.json', 
            Body=json.dumps(config, indent=2)
        )
        

        with open('bucket_config.json', 'w') as f:
            json.dump({"bucket_name": bucket_name}, f)
        print("   [OK] Configuracao salva")
        
    except Exception as e:
        print(f"   [ERRO] Erro ao criar bucket: {e}")
        return False
    

    print("\n[SAM] Criando bucket para deploy...")
    sam_bucket_suffix = random.randint(100000, 999999)
    sam_bucket_name = f"sam-deploy-{sam_bucket_suffix}"
    
    try:
        s3_client.create_bucket(Bucket=sam_bucket_name)
        print(f"   [OK] Bucket SAM criado: {sam_bucket_name}")
    except Exception as e:
        print(f"   [ERRO] Erro ao criar bucket SAM: {e}")
        return False
    

    print("\n[SAM] Configurando SAM...")
    samconfig_content = f"""version = 0.1
[default]
[default.deploy]
[default.deploy.parameters]
stack_name = "processador-nf-app"
s3_bucket = "{sam_bucket_name}"
s3_prefix = "processador-nf"
region = "us-east-1"
confirm_changeset = false
capabilities = "CAPABILITY_IAM"
parameter_overrides = "BucketName={bucket_name} GeminiApiKey={gemini_key}"
image_repositories = []"""
    
    with open('samconfig.toml', 'w') as f:
        f.write(samconfig_content)
    print("   [OK] SAM configurado")
    

    print("\n[BUILD] Executando build...")
    try:
        subprocess.run(['sam', 'build'], check=True, shell=True)
        print("   [OK] Build concluido")
    except Exception as e:
        print(f"   [ERRO] Erro no build: {e}")
        return False
    
    print("\n[DEPLOY] Executando deploy...")
    try:
        result = subprocess.run(['sam', 'deploy'], check=True, shell=True, 
                              capture_output=True, text=True)
        print("   [OK] Deploy concluido")
        

        output = result.stdout
        if "ApiEndpoint" in output:
            lines = output.split('\n')
            for i, line in enumerate(lines):
                if "ApiEndpoint" in line and i+2 < len(lines):
                    api_url = lines[i+2].strip()
                    if api_url.startswith('Value'):
                        api_url = api_url.replace('Value', '').strip()

                    if not api_url.endswith('/invoice'):
                        api_url = api_url.rstrip() + 'east-1.amazonaws.com/squad3/api/v1/invoice'
                    break
        else:
            api_url = "Verifique no console AWS"
            
    except subprocess.CalledProcessError as e:
        print(f"   [ERRO] Erro no deploy:")
        print(f"   STDOUT: {e.stdout}")
        print(f"   STDERR: {e.stderr}")
        return False
    except Exception as e:
        print(f"   [ERRO] Erro no deploy: {e}")
        return False
    

    try:
        api_config = {"api_endpoint": api_url, "status": "deployed"}
        s3_client.put_object(
            Bucket=bucket_name,
            Key='etc/api_config.json',
            Body=json.dumps(api_config, indent=2)
        )
    except:
        pass
    

    print("\n" + "="*60)
    print("[SUCESSO] SETUP CONCLUIDO COM SUCESSO!")
    print("="*60)
    print(f"[BUCKET] {bucket_name}")
    print(f"[API] {api_url}")
    print("\n[TESTE] Para testar via Postman:")
    print(f'POST: {api_url}')
    print('Body: form-data, Key: file (File), Value: selecionar nota fiscal')
    print("\n" + "="*60)
    
    return True

if __name__ == "__main__":
    if setup_complete():
        print("\n[OK] Pronto para usar!")
    else:
        print("\n[ERRO] Setup falhou. Verifique as mensagens de erro acima.")
        sys.exit(1)