import boto3

bucket_name = "#"
file_key = "#"

session = boto3.Session(profile_name="#")
textract_client = session.client("textract")

response = textract_client.detect_document_text(
    Document={
        "S3Object": {
            "Bucket": bucket_name,
            "Name": file_key
        }
    }
)

for item in response["Blocks"]:
    if item["BlockType"] == "LINE":
        print(item["Text"])
