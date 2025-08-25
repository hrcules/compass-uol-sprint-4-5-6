import boto3
import os

#tive de adcionar estas duas linhas porque não estava conseguindo abrir a imagem apenas usando o nome dela (mesmo estando no diretório)
script_dir = os.path.dirname(os.path.abspath(__file__))
image_path = os.path.join(script_dir, 'nota.jpg')

#puxa o serviço do textract da aws
textract = boto3.client('textract', region_name='us-east-1')

#pega uma imagem local e armazena sua versao binaria numa váriavel (formato aceito)
with open(image_path, 'rb') as img:
    document_bytes = img.read()

#detecta o texto no documento. Os parametros são um dicionario de Bytes com a imagem em binario como value
response = textract.detect_document_text(Document = {'Bytes': document_bytes})

for item in response['Blocks']:
    #verifica se o bloco é uma sentença
    if item['BlockType'] == 'LINE':
        print(item['Text'])