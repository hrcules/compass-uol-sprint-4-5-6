#!/usr/bin/env bash

PYTHON=""
OS_TYPE="$(uname -s)"

if command -v python3 &> /dev/null && python3 --version &> /dev/null
then
    PYTHON="python3"
elif command -v python &> /dev/null && python --version &> /dev/null
then
    PYTHON="python"
elif command -v py &> /dev/null && py --version &> /dev/null
then
    PYTHON="py"
else
    echo "Nenhum comando Python funcional encontrado."
    exit 1
fi

# Informações da AWS
echo "=> Qual o nome do seu usuário SSO?" 
read aws_profile

echo "=> Por favor, realize o login no SSO"
aws sso login --profile $aws_profile

echo "=> Qual região?" 
read aws_region

echo "=> Digite o nome do bucket S3 a ser criado:" 
read s3_bucket_name

# Google API Key
echo "=> Digite sua API Key do Google:" 
read google_api_key

# Criação do venv
echo "=> Preparando ambiente"
$PYTHON -m venv .venv

if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" || "$OSTYPE" == "win32" ]]; then
    source ./.venv/Scripts/activate
else
    source ./.venv/bin/activate
fi

# Instalação das dependencias
echo "=> Instalando depedências"
pip install -r requirements.txt

export AWS_PROFILE=$aws_profile
export AWS_REGION=$aws_region
export BUCKET_NAME=$s3_bucket_name
export GOOGLE_API_KEY=$google_api_key

$PYTHON ./aws_setup/s3/create_bucket.py

mkdir output_files

source ./aws_setup/lambda/setup_lambda.sh

echo "=> Configuração finalizada, pressione ENTER para sair."
read