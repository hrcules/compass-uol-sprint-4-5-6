# Leitor de Notas Fiscais com AWS Lambda, Textract e Gemini AI  
## Projeto 3 (Sprint 4, 5 e 6) - Squad 2  

## 📝 Descrição do Projeto  
Esta aplicação **serverless** em **AWS Lambda** recebe arquivos de notas fiscais, extrai o **texto bruto** usando **Textract**, refina os dados com **Gemini AI (LLM)**, organiza os arquivos no **S3** de acordo com a forma de pagamento e registra logs detalhados no **CloudWatch**.  
O sistema automatiza o processamento de notas fiscais e transforma informações de documentos em dados estruturados.

---

## 📌 Como Utilizar a API

### 🌐 Endpoint da API
```
POST https://4w9zq3rgd6.execute-api.us-east-1.amazonaws.com/api/v1/invoice
```

### 📤 Como Enviar uma Nota Fiscal

#### Usando curl (Terminal/CMD):
```bash
curl -X POST \
  "https://4w9zq3rgd6.execute-api.us-east-1.amazonaws.com/api/v1/invoice" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@caminho/para/sua/nota_fiscal.jpg"
```

#### Usando Postman:
1. Abra o Postman
2. Configure uma requisição **POST** para a URL acima
3. Vá para a aba **Body**
4. Selecione **form-data**
5. Adicione uma chave chamada **file** (tipo: File)
6. Faça upload da sua nota fiscal (JPG, PNG, PDF)
7. Clique em **Send**

#### Usando Python (requests):
```python
import requests

url = "https://4w9zq3rgd6.execute-api.us-east-1.amazonaws.com/api/v1/invoice"

with open("nota_fiscal.jpg", "rb") as file:
    files = {"file": file}
    response = requests.post(url, files=files)
    
print(response.json())
```

#### Usando JavaScript (fetch):
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('https://4w9zq3rgd6.execute-api.us-east-1.amazonaws.com/api/v1/invoice', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => console.log(data));
```

### 📋 Resposta da API

#### Sucesso (200):
```json
{
    "nome_emissor": "Supermercado ABC Ltda",
    "CNPJ_emissor": "12.345.678/0001-90",
    "endereco_emissor": "Rua Comercial, 123, Centro, São Paulo, SP",
    "CNPJ_CPF_consumidor": "987.654.321-00",
    "data_emissao": "08/09/2025",
    "numero_nota_fiscal": "001234",
    "serie_nota_fiscal": "1",
    "valor_total": "125.50",
    "forma_pgto": "pix"
}
```

#### Erro (400/500):
```json
{
    "error": "Nenhum arquivo encontrado",
    "details": "Arquivo deve ser enviado no campo 'file'"
}
```

### 📁 Tipos de Arquivo Suportados
- **Imagens**: JPG, JPEG, PNG
- **Documentos**: PDF
- **Tamanho máximo**: 10MB

### ⚡ Tempo de Processamento
- **Imagens simples**: 3-5 segundos
- **PDFs complexos**: 10-15 segundos

---

## 📌 Como a Avaliação Foi Desenvolvida

1. **Recepção de arquivos:** implementação de API REST (`POST /api/v1/invoice`) para envio de notas fiscais.  
2. **Armazenamento inicial:** upload dos arquivos no bucket **S3**.  
3. **Extração de texto:** uso do **AWS Textract** para capturar o texto das notas.  
4. **Refinamento de dados:** aplicação do **Gemini AI (LLM)** para gerar respostas estruturadas a partir do texto extraído.  
5. **Organização no S3:** classificação automática das notas em pastas `Dinheiro_PIX` ou `Outros` conforme a forma de pagamento.  
6. **Monitoramento e logs:** utilização do **CloudWatch** para registrar detalhes do processamento.  
7. **Estrutura:** divisão do código em arquivos separados (`main.py`, `s3_utils.py`, `textract_process.py`, `llm_process.py`, `multipart_utils.py`) para maior organização e manutenibilidade.

## ⚙️ Tecnologias Utilizadas  

### 🔧 Backend e Serverless  

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white&style=flat) ![AWS Lambda](https://img.shields.io/badge/AWS_Lambda-FF9900?logo=amazon-aws&logoColor=white&style=flat) ![AWS S3](https://img.shields.io/badge/Amazon_S3-569A31?logo=amazon-aws&logoColor=white&style=flat) ![AWS Textract](https://img.shields.io/badge/AWS_Textract-FF9900?logo=amazon-aws&logoColor=white&style=flat) ![Boto3](https://img.shields.io/badge/Boto3-232F3E?logo=python&logoColor=white&style=flat) ![CloudWatch](https://img.shields.io/badge/AWS_CloudWatch-FF9900?logo=amazon-aws&logoColor=white&style=flat)  

- **Python**: linguagem principal da aplicação.  
- **AWS Lambda**: execução serverless do código.  
- **AWS S3**: armazenamento e organização dos arquivos.  
- **AWS Textract**: extração do texto bruto das notas fiscais.  
- **Boto3**: SDK oficial da AWS para Python.  
- **CloudWatch**: registro de logs detalhados para monitoramento e depuração.  

---

### 📦 Bibliotecas e Utils  

![google.generativeai](https://img.shields.io/badge/Gemini_AI-FF6F61?style=flat)  

- **json, base64, logging, os, boto3**: manipulação de dados, arquivos, logs e serviços AWS.  
- **google.generativeai**: integração com **Gemini AI** para refinamento dos dados extraídos.

---

## 📁 Estrutura de Pastas  
```bash
.
├── app/                    
│   ├── main.py             # Lambda handler principal
│   ├── multipart_utils.py  # Utilitário para leitura de arquivos multipart
│   ├── s3_utils.py         # Funções de upload no S3
│   ├── textract_process.py # Extração de texto da nota fiscal via Textract
│   └── llm_process.py      # Refinamento e extração de dados estruturados via Gemini AI
```

## 📌 Organização dos Arquivos no S3

O sistema organiza automaticamente os arquivos processados:

```
bucket-name/
├── raw/              # Arquivos originais (backup)
├── Dinheiro_PIX/     # Pagamentos em dinheiro ou PIX
└── Outros/           # Cartão, boleto, transferência, etc.
```

**Fluxo de organização:**
1. Arquivo enviado → salvo em `raw/` (preserva original)
2. Textract extrai dados → Gemini processa
3. Sistema identifica forma de pagamento
4. Arquivo copiado para pasta apropriada baseada no pagamento

## 📌 Dificuldades Encontradas

- Refinamento do texto extraído para gerar uma **resposta estruturada** usando o **Gemini AI (LLM)**
- Tratamento de encoding de caracteres especiais em ambiente AWS Lambda
- Configuração adequada de timeout para processamento de documentos complexos
- Implementação de CORS para suporte a uploads via navegador

## Autores

- [@André Vasconcelos](https://github.com/AndreVasconcel)
- [@Darysthon Guimarães](https://github.com/Darysthon)
- [@Larissa Carvalho](https://github.com/larissacarvalho04)
- [@Maria Sabina](https://github.com/msassas)