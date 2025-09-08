# -*- coding: utf-8 -*-
import boto3

def extractData(file_key, bucket_name):
    textract_client = boto3.client("textract")
    response = textract_client.analyze_document(
        Document={
            "S3Object": {
                "Bucket": bucket_name,
                "Name": f"raw/{file_key}"
            }
        },
        FeatureTypes=["TABLES", "FORMS"]
    )

    texto_nf = ""

    for block in response.get("Blocks", []):
        if block["BlockType"] == "LINE":
            texto_nf += block["Text"] + " "

    return texto_nf