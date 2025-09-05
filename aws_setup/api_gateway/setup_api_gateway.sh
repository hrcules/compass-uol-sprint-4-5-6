echo "=> Iniciando configuração do API Gateway"

api_gateway_name=squad1-projeto3-api-gateway
statement_id="stmt-$(date +%s)-$RANDOM"

echo " > Criando API-Gateway '$api_gateway_name'"

api_id=$(aws apigateway create-rest-api \
    --name $api_gateway_name \
    --description "API REST para o projeto 3 do Squad 1" \
    --region $aws_region \
    --profile $aws_profile \
    --query "id" \
    --output text 2>/dev/null)

# Corrige o conflito do bash tentar interpretar o '~' quando o caminho contém espaço
echo '{
  "patchOperations": [
    {
      "op": "add",
      "path": "/binaryMediaTypes/multipart~1form-data",
      "value": ""
    }
  ]
}' > patch.json

echo " > Adicionando mídia binária 'multipart/form-data'"
aws apigateway update-rest-api \
    --rest-api-id $api_id \
    --cli-input-json file://patch.json \
    --region $aws_region \
    --profile $aws_profile > /dev/null

rm patch.json

echo " > Criando o recurso '/v1/invoice'"

parent_id=$(aws apigateway get-resources \
    --rest-api-id $api_id \
    --query "items[0].id" \
    --output text \
    --profile $aws_profile 2>/dev/null)

resource_id=$(aws apigateway create-resource \
    --rest-api-id $api_id \
    --parent-id $parent_id \
    --path-part "v1" \
    --region $aws_region \
    --profile $aws_profile \
    --query "id" \
    --output text 2>/dev/null)

resource_invoice_id=$(aws apigateway create-resource \
    --rest-api-id $api_id \
    --parent-id $resource_id \
    --path-part "invoice" \
    --region $aws_region \
    --profile $aws_profile \
    --query "id" \
    --output text 2>/dev/null)

echo " > Criando o método POST para o recurso '/v1/invoice'"
aws apigateway put-method \
    --rest-api-id $api_id \
    --resource-id $resource_invoice_id \
    --http-method POST \
    --authorization-type NONE \
    --region $aws_region \
    --profile $aws_profile 2>/dev/null

echo " > Conectando API Gateway à Lambda"

lambda_arn=$(aws lambda get-function \
    --function-name $aws_lambda_name \
    --region $aws_region \
    --profile $aws_profile \
    --query "Configuration.FunctionArn" \
    --output text 2>/dev/null)

aws apigateway put-integration \
    --rest-api-id $api_id \
    --resource-id $resource_invoice_id \
    --http-method POST \
    --integration-http-method POST \
    --type AWS_PROXY \
    --uri arn:aws:apigateway:$aws_region:lambda:path/2015-03-31/functions/$lambda_arn/invocations \
    --region $aws_region \
    --profile $aws_profile 2>/dev/null

aws lambda add-permission \
    --function-name $aws_lambda_name \
    --principal apigateway.amazonaws.com \
    --statement-id "$statement_id" \
    --action "lambda:InvokeFunction" \
    --source-arn arn:aws:execute-api:$aws_region:$aws_account_id:$api_id/*/POST/v1/invoice \
    --region $aws_region \
    --profile $aws_profile 2>/dev/null

echo " > Criando deployment"
deployment_id=$(aws apigateway create-deployment \
    --rest-api-id $api_id \
    --region $aws_region \
    --profile $aws_profile \
    --query "id" \
    --output text)

echo " > Criando o estágio 'api'"
aws apigateway create-stage \
    --rest-api-id $api_id \
    --deployment-id $deployment_id \
    --stage-name api \
    --region $aws_region \
    --profile $aws_profile 2>/dev/null

api_url="https://$api_id.execute-api.$aws_region.amazonaws.com/api/v1/invoice"
echo "API disponível em: $api_url"
