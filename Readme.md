# Projeto 3 (Sprint 4, 5 e 6) - Squad 3

## 📋 Sobre
Este projeto foi desenvolvido como parte da Sprint 4, 5 e 6 do programa de formação em Inteligência Artificial, promovido pela Compass UOL com a AWS.

O objetivo foi criar uma API REST em Python, executada via AWS Lambda, capaz de receber uma imagem de nota fiscal eletrônica (simplificada), armazená-la em um bucket S3, processá-la com o Amazon Textract e aplicar técnicas de NLP para identificar os principais elementos.

Para refinamento e padronização dos dados extraídos, foi utilizada a API do Gemini (Google AI), que retorna as informações estruturadas em formato JSON.

As notas são classificadas em pastas distintas no S3 (dinheiro ou outros) de acordo com a forma de pagamento. Os resultados e logs são monitorados com o CloudWatch.

## ⚡ Funcionalidades
- Processamento automático de notas fiscais via OCR
- Extração de dados estruturados usando Textract e IA
- Organização automática de arquivos no S3 por forma de pagamento
- API REST para upload e processamento de documentos

## 📊 Dados Extraídos
- Nome do emissor
- CNPJ do emissor
- Endereço do emissor
- CNPJ/CPF do consumidor
- Data de emissão
- Número da nota fiscal
- Série da nota fiscal
- Valor total
- Forma de pagamento

## 🏗️ Arquitetura
- **Lambda Function**: Processamento serverless
- **API Gateway**: Endpoint REST
- **S3**: Armazenamento de arquivos
- **Textract**: OCR para extração de texto
- **Gemini AI**: Refinamento de dados extraídos

## 🗂️ Estrutura do S3
```
bucket/
├── temp/           # Arquivos temporários
└── NF/
    ├── Dinheiro/   # PIX e dinheiro
    └── Outros/     # Cartão e outros métodos
```

## 🛠️ Tecnologias
- **Python 3.x**
- **AWS Lambda**
- **AWS Textract**
- **AWS S3**
- **spaCy** (processamento de linguagem natural)
- **Google Gemini AI**
- **Boto3** (SDK AWS)

## 📈 Logs e Monitoramento
- Logs estruturados com prefixos por módulo
- CloudWatch Logs automático
- Rastreamento de Request ID
- Tratamento de exceções com stack trace

## 👥 AUTORES - SQUAD 3

- [Cláudio Crispim Campos Júnior](https://github.com/claudi0jr)  
- [Hercules da Costa Silva Filho]()  
- [Lucas Marcelino Lima Gomes]()  
- [Paulo Jose Ribeiro Souza]()  

