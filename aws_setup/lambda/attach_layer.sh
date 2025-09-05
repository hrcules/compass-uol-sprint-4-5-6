echo "=> Iniciando criação da camada do Lambda" 
aws lambda publish-layer-version \
    --layer-name squad1-projeto3-layer \
    --description "Layer contendo as depedências necessáris para usar: Flask, Gemini SDK e Serverless-WSGI" \
    --zip-file fileb://./aws_setup/squad1-projeto3-layer.zip \
    --compatible-runtimes python3.13 \
    --region $aws_region \
    --profile $aws_profile > /dev/null

latest_layer_arn=$(aws lambda list-layer-versions \
    --layer-name squad1-projeto3-layer \
    --region $aws_region \
    --profile $aws_profile \
    --query "LayerVersions[0].LayerVersionArn" \
    --output text)

echo " > Integrando layer à Lambda '$aws_lambda_name'" 

aws lambda update-function-configuration \
    --function-name $aws_lambda_name \
    --layers $latest_layer_arn \
    --region $aws_region \
    --profile $aws_profile > /dev/null

sleep 10

source ./aws_setup/api_gateway/setup_api_gateway.sh