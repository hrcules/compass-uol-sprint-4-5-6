from dotenv import load_dotenv
import os
import boto3

# Carrega as variáveis do arquivo .env
load_dotenv()

# Lê o nome do perfil do ambiente
aws_profile = os.getenv("AWS_PROFILE")
bucket_name = os.getenv("BUCKET_NAME")
region = os.getenv("REGION")

# Configurações iniciais
BUCKET_NAME = bucket_name
REGION = region

# Cria uma sessão usando o perfil SSO correto
session = boto3.Session(profile_name=aws_profile)
s3 = session.client('s3', region_name=REGION)

# Criar o bucket
def create_bucket(bucket_name, region):
    try:
        if region == 'us-east-1':
            s3.create_bucket(Bucket=bucket_name)
        else:
            s3.create_bucket(
                Bucket=bucket_name,
                CreateBucketConfiguration={'LocationConstraint': region}
            )
        print(f'Bucket "{bucket_name}" criado com sucesso.')
    except Exception as e:
        print(f'Aviso/Erro ao criar bucket: {e}')

if __name__ == "__main__":
    create_bucket(BUCKET_NAME, REGION)