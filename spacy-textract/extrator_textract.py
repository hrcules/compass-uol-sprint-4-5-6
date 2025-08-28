import boto3
from nlp_notafiscal import refinandoDados

bucket_name = "#"
file_key = "#"

session = boto3.Session(profile_name="#")
textract_client = session.client("textract")

response = textract_client.analyze_document(
    Document={
        "S3Object": {
            "Bucket": bucket_name,
            "Name": file_key
        }
    },
    FeatureTypes=["TABLES", "FORMS"]
)

texto_nf = ""

for block in response.get("Blocks", []):
    if block["BlockType"] == "LINE":
        texto_nf += block["Text"] + " "

refinandoDados(texto_nf)