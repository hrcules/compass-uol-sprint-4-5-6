import boto3, os
from app.logger import log_event

try:
    SSO_PROFILE = boto3.session.Session().available_profiles[0]
    session = boto3.Session(profile_name=SSO_PROFILE)
    s3 = session.client("s3", region_name="us-east-1")
except Exception as e:
    s3 = boto3.client("s3", region_name="us-east-1")

BUCKET_NAME = os.environ["BUCKET_NAME"]

def upload_to_s3(file, filename):
    try:
        s3.upload_fileobj(file, BUCKET_NAME, f"notas/{filename}")
        log_event(f"Upload concluído: notas/{filename}")
        return f"https://{BUCKET_NAME}.s3.amazonaws.com/notas/{filename}"
    except Exception as e:
        log_event(f"Erro no upload para o S3: {e}")
        raise

def move_to_payment_folder(filename, paymentType):
    destination_folder = "outros"

    if paymentType and paymentType.lower() in ["dinheiro", "pix"]:
        destination_folder = paymentType.lower()
    
    source = f"notas/{filename}"
    destination = f"{destination_folder}/{filename}"

    try:
        s3.copy_object(
            Bucket=BUCKET_NAME,
            CopySource={"Bucket": BUCKET_NAME, "Key": source},
            Key=destination
        )

        s3.delete_object(Bucket=BUCKET_NAME, Key=source)
        log_event(f"Arquivo {filename} movido para {destination_folder}/")

    except Exception as e:
        log_event(f"Erro ao mover o arquivo no S3: {e}")
        raise
