#!/usr/bin/env python3
"""
Script simples para testar a Lambda com a imagem NFCEmodelo.jpg
Usa configurações do arquivo .env automaticamente
"""

import boto3
import os
import time
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Carrega configurações do arquivo .env
load_dotenv()

# Configurações do .env
AWS_PROFILE = os.getenv("AWS_PROFILE", "default")
BUCKET_NAME = os.getenv("BUCKET_NAME", "nf-processor-bucket")
REGION = os.getenv("REGION", "us-east-1")
LAMBDA_FUNCTION_NAME = os.getenv("LAMBDA_FUNCTION_NAME", "nf-processor")

def test_nfce_modelo():
    """Testa a Lambda com a imagem NFCEmodelo.jpg usando configurações do .env"""
    
    print("🧾 TESTE COM NFCE MODELO")
    print("=" * 40)
    print(f"AWS Profile: {AWS_PROFILE}")
    print(f"Bucket: {BUCKET_NAME}")
    print(f"Região: {REGION}")
    print(f"Função Lambda: {LAMBDA_FUNCTION_NAME}")
    print(f"Arquivo: NFCEmodelo.jpg")
    print("=" * 40)
    
    # Verifica se o arquivo existe
    nfce_path = Path("assets/NFs/NFs/NFCEmodelo.jpg")
    if not nfce_path.exists():
        print(f"❌ Arquivo não encontrado: {nfce_path}")
        return False
    
    print(f"✅ Arquivo encontrado: {nfce_path}")
    print(f"📏 Tamanho: {nfce_path.stat().st_size / 1024:.1f} KB")
    
    # Cria sessão AWS com o perfil configurado
    try:
        session = boto3.Session(profile_name=AWS_PROFILE)
        s3 = session.client('s3', region_name=REGION)
        print(f"✅ Cliente S3 conectado (profile: {AWS_PROFILE})")
    except Exception as e:
        print(f"❌ Erro ao conectar S3: {e}")
        print("💡 Verifique se o perfil AWS está configurado corretamente")
        return False
    
    # Verifica se o bucket existe
    try:
        s3.head_bucket(Bucket=BUCKET_NAME)
        print(f"✅ Bucket '{BUCKET_NAME}' acessível")
    except Exception as e:
        print(f"❌ Bucket '{BUCKET_NAME}' não acessível: {e}")
        return False
    
    # Gera chave única para o teste
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    key = f"teste_nfce_modelo_{timestamp}.jpg"
    
    try:
        # Upload da imagem
        print(f"\n📤 Fazendo upload para: s3://{BUCKET_NAME}/{key}")
        
        with open(nfce_path, 'rb') as f:
            s3.upload_fileobj(
                f, 
                BUCKET_NAME, 
                key,
                ExtraArgs={'ContentType': 'image/jpeg'}
            )
        
        print("✅ Upload concluído!")
        
        # Aguarda processamento da Lambda
        print(f"\n⏳ Aguardando processamento pela Lambda '{LAMBDA_FUNCTION_NAME}'...")
        print("(A Lambda deveria ser ativada automaticamente pelo trigger S3)")
        
        # Verifica o processamento por 60 segundos
        for i in range(12):  # 12 x 5s = 60s
            time.sleep(5)
            print(f"   {(i+1)*5}s...", end="", flush=True)
            
            # Verifica se o arquivo foi movido para alguma pasta
            moved_to = None
            for folder in ['dinheiropix', 'outros']:
                try:
                    moved_key = f"{folder}/{key}"
                    s3.head_object(Bucket=BUCKET_NAME, Key=moved_key)
                    moved_to = folder
                    break
                except:
                    continue
            
            if moved_to:
                print(f"\n\n✅ SUCESSO! Arquivo processado e movido para: {moved_to}/")
                
                # Verifica se existe arquivo JSON com os dados extraídos
                json_key = f"{moved_to}/{key.replace('.jpg', '.json')}"
                try:
                    json_obj = s3.get_object(Bucket=BUCKET_NAME, Key=json_key)
                    json_content = json_obj['Body'].read().decode('utf-8')
                    
                    print(f"\n📄 DADOS EXTRAÍDOS PELO TEXTRACT:")
                    print("=" * 40)
                    
                    import json
                    extracted_data = json.loads(json_content)
                    
                    # Mostra os dados principais extraídos
                    if extracted_data:
                        for key_name, value in extracted_data.items():
                            print(f"📋 {key_name}: {value}")
                        
                        # Determina o método de pagamento detectado
                        payment_method = "Dinheiro/PIX" if moved_to == "dinheiropix" else "Outros métodos"
                        print(f"\n💳 Método de pagamento detectado: {payment_method}")
                    else:
                        print("⚠️ JSON vazio - Textract não extraiu dados")
                    
                    print("=" * 40)
                    
                except Exception as e:
                    print(f"\n⚠️ Arquivo JSON não encontrado: {json_key}")
                    print(f"   Erro: {e}")
                    print("💡 A Lambda pode não estar gerando o JSON corretamente")
                
                # Mostra informações do arquivo processado
                try:
                    obj_info = s3.head_object(Bucket=BUCKET_NAME, Key=f"{moved_to}/{key}")
                    print(f"\n📁 Localização final: s3://{BUCKET_NAME}/{moved_to}/{key}")
                    print(f"⏰ Processado em: {obj_info.get('LastModified', 'N/A')}")
                except:
                    pass
                
                # Remove os arquivos de teste (limpeza)
                print("\n🧹 Removendo arquivos de teste...")
                try:
                    s3.delete_object(Bucket=BUCKET_NAME, Key=f"{moved_to}/{key}")
                    print("✅ Arquivo de imagem removido")
                    
                    # Remove também o JSON se existir
                    try:
                        s3.delete_object(Bucket=BUCKET_NAME, Key=json_key)
                        print("✅ Arquivo JSON removido")
                    except:
                        pass
                        
                except Exception as e:
                    print(f"⚠️ Erro ao remover arquivos: {e}")
                
                return True
        
        print(f"\n\n⏰ TIMEOUT após 60 segundos")
        print("❌ O arquivo não foi processado no tempo esperado")
        
        # Verifica se o arquivo ainda está na localização original
        try:
            s3.head_object(Bucket=BUCKET_NAME, Key=key)
            print(f"⚠️ Arquivo ainda está em: s3://{BUCKET_NAME}/{key}")
            print("💡 Possíveis causas:")
            print("   - Lambda não foi ativada pelo trigger S3")
            print("   - Erro na execução da Lambda")
            print("   - Trigger S3 não configurado corretamente")
            
            # Remove arquivo que não foi processado
            s3.delete_object(Bucket=BUCKET_NAME, Key=key)
            print("🧹 Arquivo não processado removido")
            
        except:
            print("🤔 Arquivo não está mais na localização original")
            print("   Pode ter sido processado, mas não encontrado nas pastas esperadas")
        
        return False
        
    except Exception as e:
        print(f"\n❌ Erro durante o teste: {e}")
        
        # Tenta limpar em caso de erro
        try:
            s3.delete_object(Bucket=BUCKET_NAME, Key=key)
        except:
            pass
        
        return False

def main():
    """Função principal"""
    
    print("🚀 TESTE DA LAMBDA NF PROCESSOR")
    print("=" * 50)
    print("📋 Usando configurações do arquivo .env")
    
    # Verifica se o arquivo .env existe
    if not Path(".env").exists():
        print("❌ Arquivo .env não encontrado!")
        print("💡 Crie um arquivo .env com as configurações:")
        print("""
AWS_PROFILE=seu-profile
BUCKET_NAME=seu-bucket-name
REGION=us-east-1
LAMBDA_FUNCTION_NAME=nf-processor
        """)
        return False
    
    # Verifica se python-dotenv está instalado
    try:
        from dotenv import load_dotenv
    except ImportError:
        print("❌ Biblioteca python-dotenv não instalada!")
        print("💡 Instale com: pip install python-dotenv")
        return False
    
    # Executa o teste
    success = test_nfce_modelo()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 TESTE CONCLUÍDO COM SUCESSO!")
        print("✅ A Lambda está funcionando corretamente")
        print("✅ O processamento de NF está operacional")
    else:
        print("🚨 TESTE FALHOU!")
        print("❌ Verifique:")
        print("   - Se a Lambda foi deployada corretamente")
        print("   - Se o trigger S3 está configurado") 
        print("   - Se as permissões IAM estão corretas")
        print("   - Os logs da Lambda no CloudWatch")
        
        print(f"\n💡 Para ver logs da Lambda:")
        print(f"aws logs tail /aws/lambda/{LAMBDA_FUNCTION_NAME} --follow")
    
    return success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
