echo "=> Iniciando configuração da Lambda"
echo " > Digite o nome da Lambda a ser criada:"
read aws_lambda_name

aws_account_id=$(aws sts get-caller-identity --profile $aws_profile --query "Account" --output text)
ROLE_NAME=$aws_lambda_name-role
echo "AWS ACCOUNT ID: $aws_account_id"

echo " > Criando role '$ROLE_NAME':"
source ./aws_setup/lambda/generate_lambda_role.sh

echo " > Copiando arquivos..."
mkdir -p ./output_files/lambda-package/app

cd ./output_files/lambda-package

cp -r ../../app/* ./app
cp ../../lambda_function.py .

# echo " > Arquivos copiados para o pacote da Lambda"

echo " > Zipando arquivos..."
zip -r ../../output_files/lambda-package.zip .

cd ..
cd ..

aws iam create-role \
    --role-name $ROLE_NAME \
    --assume-role-policy-document file://./output_files/lambda-policy.json \
    --region $aws_region \
    --profile $aws_profile > /dev/null

aws iam attach-role-policy \
    --role-name $ROLE_NAME \
    --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole \
    --region $aws_region \
    --profile $aws_profile > /dev/null

aws iam put-role-policy \
    --role-name $ROLE_NAME \
    --policy-name $ROLE_NAME-policy \
    --policy-document file://./output_files/lambda-custom-roles.json \
    --region $aws_region \
    --profile $aws_profile > /dev/null

while true; do
    role_status=$(aws iam get-role --role-name $ROLE_NAME --region $aws_region --profile $aws_profile --query "Role.AssumeRolePolicyDocument.Statement[0].Action" --output text)
    
    if [[ "$role_status" == "sts:AssumeRole" ]]; then
        echo "Role '$ROLE_NAME' está disponível. Prosseguindo com a criação da Lambda."
        sleep 10
        break
    else
        echo "Role '$ROLE_NAME' ainda não está disponível. Aguardando..."
        sleep 10
    fi
done

echo " > Criando Lambda function '$aws_lambda_name'"

aws lambda create-function \
    --function-name $aws_lambda_name \
    --runtime python3.13 \
    --role arn:aws:iam::$aws_account_id:role/$ROLE_NAME \
    --handler lambda_function.lambda_handler \
    --zip-file fileb://./output_files/lambda-package.zip \
    --timeout 60 \
    --memory-size 192 \
    --region $aws_region \
    --profile $aws_profile \
    --environment "Variables={BUCKET_NAME=$s3_bucket_name,GOOGLE_API_KEY=$google_api_key}" > /dev/null

sleep 10

source ./aws_setup/lambda/attach_layer.sh