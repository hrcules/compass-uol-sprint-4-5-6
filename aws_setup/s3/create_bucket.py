import os
import boto3
from botocore.exceptions import ClientError

def create_bucket(bucket_name, region):
    aws_profile = os.getenv("AWS_PROFILE")
    session = boto3.Session(profile_name=aws_profile)
    s3 = session.client("s3", region_name=region)
    
    try:
        s3.head_bucket(Bucket=bucket_name)
        print(f"Bucket '{bucket_name}' já existe.")
    except ClientError as e:
        if e.response["Error"]["Code"] == "404":
            try:
                if region == "us-east-1":
                    s3.create_bucket(Bucket=bucket_name)
                else:
                    s3.create_bucket(
                        Bucket=bucket_name,
                        CreateBucketConfiguration={"LocationConstraint": region}
                    )
                print(f"Bucket '{bucket_name}' criado com sucesso na região {region}.")
            except ClientError as create_error:
                print(f"Erro ao criar o bucket: {create_error}")
        else:
            print(f"Erro ao acessar o bucket: {e}")


if __name__ == "__main__":
    aws_region = os.getenv("AWS_REGION")
    bucket_name = os.getenv("BUCKET_NAME")

    if (not aws_region or not bucket_name):
        print("Erro: As variáveis de ambiente AWS_REGION ou BUCKET_NAME não estão definidas.")
    else:
        create_bucket(bucket_name, aws_region)
