from aws_cdk import (
    Stack,
    Duration,
    aws_s3 as s3,
    aws_lambda as _lambda,
    aws_apigateway as apigw,
    aws_iam as iam,
    aws_lambda_python_alpha as lambda_alpha
)
from constructs import Construct
import os

GOOGLE_API_KEY = os.environ.get('GOOGLE_API_KEY', '<YOUR_GoogleAPIKey_HERE>')

class InfraStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Bucket S3
        bucket = s3.Bucket(self, "NotasFiscaisBucket")

        # Layer para rodar o spacy e o modelo
        deps_layer = _lambda.LayerVersion(
            self,
            "DepsLayerFromZip",
            code=_lambda.Code.from_asset("../layer/spacy_layerv3.zip"),
            compatible_runtimes=[_lambda.Runtime.PYTHON_3_10],
            description="Layer de dependências para spaCy"
        )

        # Lambda que irá rodar o projeto
        receber_lambda = _lambda.Function(
            self, "LambdaTeste",
            runtime=_lambda.Runtime.PYTHON_3_10,
            handler="lambda_function.lambda_handler",
            code=_lambda.Code.from_asset("../src"),  # pega os arquivos da pasta src
            timeout=Duration.minutes(2),
            memory_size=1024,
            environment={
                "S3_BUCKET": bucket.bucket_name,
                "GOOGLE_API_KEY": GOOGLE_API_KEY
            },
            layers=[deps_layer]
        )
        bucket.grant_read_write(receber_lambda)

        # Permissão para usar Textract
        receber_lambda.add_to_role_policy(
            iam.PolicyStatement(
                actions=["textract:*"],
                resources=["*"]
            )
        )



        # API Gateway apontando para a Lambda
        api = apigw.RestApi(
            self,
            "NotaFiscalApi",
            rest_api_name="Nota Fiscal API",
            binary_media_types=[
                "multipart/form-data",
                "image/jpg",
                "image/jpeg",
                "image/png"
            ]
        )

        # Cria uma integração proxy Lambda
        lambda_integration = apigw.LambdaIntegration(
            receber_lambda,
            proxy=True # Habilita o Lambda Proxy Integration
        )

        # endpoint: /api/v1/invoice
        invoices = api.root.add_resource("api").add_resource("v1").add_resource("invoice")

        # Adiciona o método POST usando a integração proxy
        invoices.add_method("POST", lambda_integration)
