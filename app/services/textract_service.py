import boto3

try:
    SSO_PROFILE = boto3.session.Session().available_profiles[0]
    session = boto3.Session(profile_name=SSO_PROFILE)
    textract = session.client("textract")
except Exception as e:
    textract = boto3.client("textract")

def analyzeImagePath(imgPath):
    with open(imgPath, "rb") as imgBinary:
        response = textract.analyze_expense(
            Document={
                "Bytes": imgBinary.read()
            }
        )

    return response

def analyzeImageBytes(imgBytes):
    response = textract.analyze_expense(
            Document={
                "Bytes": imgBytes
            }
    )

    return response