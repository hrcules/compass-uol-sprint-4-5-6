import boto3, os
from botocore.exceptions import ClientError
from app.logger import log_event

try:
    SSO_PROFILE = boto3.session.Session().available_profiles[0]
    session = boto3.Session(profile_name=SSO_PROFILE)
    textract = session.client("textract", region_name="us-east-1")
except Exception as e:
    textract = boto3.client("textract", region_name="us-east-1")

def textract_analyze_image(filename):
    log_event(f"Iniciando análise com analyze_expense para {filename}")
    try:
        response = textract.analyze_expense(
            Document={
                "S3Object": {
                    "Bucket": os.environ["BUCKET_NAME"],
                    "Name": f"notas/{filename}"
                    }
                }
        )
    except ClientError as e:
        log_event(f"Erro AWS Textract: {e}")
        raise
    
    log_event("Operação do textract concluída.")

    return response