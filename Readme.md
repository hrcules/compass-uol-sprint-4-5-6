# Leitor de Notas Fiscais com AWS Lambda, Textract e Gemini AI  
## Projeto 3 (Sprint 4, 5 e 6) - Squad 2  

## 📝 Descrição do Projeto  
Esta aplicação **serverless** em **AWS Lambda** recebe arquivos de notas fiscais, extrai o **texto bruto** usando **Textract**, refina os dados com **Gemini AI (LLM)**, organiza os arquivos no **S3** de acordo com a forma de pagamento e registra logs detalhados no **CloudWatch**.  
O sistema automatiza o processamento de notas fiscais e transforma informações de documentos em dados estruturados.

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

## 📌 Como Utilizar

## 📌 Dificuldades Encontradas

- Refinamento do texto extraído para gerar uma **resposta estruturada** usando o **Gemini AI (LLM)**

## Autores

- [@André Vasconcelos](https://github.com/AndreVasconcel)
- [@Darysthon Guimarães](https://github.com/Darysthon)
- [@Larissa Carvalho](https://github.com/larissacarvalho04)
- [@Maria Sabina](https://github.com/msassas)