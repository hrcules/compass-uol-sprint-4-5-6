# PROJETO 3 - SPRINT 4, 5 e 6 | INTELIGÊNCIA ARTIFICIAL

## 🧠 SOBRE O PROJETO

Este projeto foi desenvolvido como parte da **Sprint 4, 5 e 6** do programa de **formação em Inteligência Artificial**, promovido pela **Compass UOL** em parceria com a **AWS**.

O objetivo foi criar uma **API REST em Python**, executada via **AWS Lambda**, capaz de receber uma imagem de **nota fiscal eletrônica (simplificada)**, armazená-la em um **bucket S3**, processá-la com o **Amazon Textract** e aplicar **técnicas de NLP** para identificar os principais elementos.  

Para **refinamento e padronização dos dados extraídos**, foi utilizada a **API do Gemini** (Google AI), que retorna as informações estruturadas em formato **JSON**.

As notas são classificadas em pastas distintas no S3 (`dinheiro` ou `outros`) de acordo com a forma de pagamento. Os resultados e logs são monitorados com o **CloudWatch**.

***

## 📁 ESTRUTURA DE PASTAS

```basht
📁 sprints-4-5-6-junho/
├── 📁assets/                       # Diagramas, imagens e exemplos de notas fiscais
│   └── NFs/                         # Notas fiscais de exemplo
├── 📁lambda_func/                  # Função Lambda principal
│   ├── lambda_function.py
│   └── requirements.txt             # Dependências da Lambda
├── create_bucket.py                 # Script para criar bucket no S3
└── README.md                        # Documentação do projeto
```

***

## ⚙️ FUNCIONALIDADES IMPLEMENTADAS

- 📤 Upload de uma **nota fiscal (imagem)** via API REST (`POST /api/v1/invoice`)
- ☁️ Armazenamento do arquivo no **Amazon S3**
- 🔎 Extração automática dos dados com o **Amazon Textract**
- 🧩 Processamento de linguagem com **LLM**
- 🤖 Refinamento e padronização em **JSON via Gemini API**
- 🗂 Classificação automática no S3 (pasta `dinheiro` ou `outros`)
- 📡 Retorno estruturado dos dados em **JSON** para o cliente
- 📊 Monitoramento e registro de logs com o **CloudWatch**
- 🧪 Testes para serviços (S3, Textract, Lambda)

***

## 🛠️ TECNOLOGIAS UTILIZADAS

- `Python 3.10`
- `AWS Lambda`
- `Amazon API Gateway`
- `Amazon S3`
- `Amazon Textract`
- `AWS CloudWatch`
- `Gemini API`
- `Git/GitHub`

***

## 🧪 DETALHES DO DESENVOLVIMENTO

- A API foi criada em Python e exposta via **API Gateway + Lambda**.
- As notas fiscais são enviadas via **POST /api/v1/invoice** e armazenadas no S3.
- O **Amazon Textract** processa a imagem e retorna os textos da nota.
- Técnicas de **LLM** foram aplicadas para identificar nome, CNPJ, endereço, CPF do consumidor, data, número da nota fiscal, série da nota fiscal, valores e forma de pagamento.
- O **Gemini API** foi usado para padronizar os resultados no formato JSON. 
- As notas são classificadas automaticamente no bucket S3 de acordo com a forma de pagamento.
- Os logs do processamento são enviados para o **CloudWatch**.

***

## 🚧 DIFICULDADES ENCONTRADAS

- ⚠️ Reconhecimento de imagens de baixa qualidade com **Textract**  
- ⚠️ Configuração de permissões **IAM para Textract, S3 e CloudWatch**  
- ⚠️ Integração do **Lambda** com **API Gateway** e timeout em arquivos grandes**  
- ⚠️ Padronização dos campos via **Gemini API**, principalmente quando havia dados ausentes**  
- ⚠️ Custos de requisições simultâneas no **Textract** + **Gemini**   

***

## 🚀 DEPLOY NA AWS

1. **Criar bucket no S3:**

```bash
python create_bucket.py
```

2. **Configurar permissiões no IAM:**
Crie uma Role no IAM com permissões:

- AmazonS3FullAccess
- AmazonTextractFullAccess
- CloudWatchLogsFullAccess

3. **Empacotar a função Lambda:**

```bash
cd lambda_func
pip install -r requirements.txt -t .
zip -r9 ../lambda_package.zip .
```

4. **Criar a função no Lambda:**

- Acesse o console AWS Lambda
- Crie uma nova função --> Upload do **lambda_package.zip**
- Configure as variáveis de ambiente:
   - **BUCKET_NAME**
   - **GEMINI_API_KEY**

5. **Expor via API Gateway:**

- Crie uma rota **POST /api/v1/invoice**
- Integre com a função Lambda

***

## 🖥️ COMO UTILIZAR O SISTEMA

1. **Clone o repositório:**

  ```bash
   git clone https://github.com/Compass-pb-aws-2025-JUNHO/sprints-4-5-6-junho.git
   ```

2. **Acesse a pasta do projeto:**

  ```bash
   cd sprints-4-5-6-junho
   ```

3. **Troque para a branch do Squad 4:**

  ```bash
   git checkout squad-4
   ```

4. **Instale as dependências:**

  ```bash
   pip install -r requirements.txt
   ```

5. **Configure as variáveis no `.env`:**

  ```bash
   AWS_ACCESS_KEY_ID=sua_chave
   AWS_SECRET_ACCESS_KEY=sua_chave_secreta
   AWS_REGION=sua_regiao
   S3_BUCKET_NAME=seu-bucket
   GEMINI_API_KEY=sua_chave_gemini
   ```

6. **Teste a API (exemplo com curl):**

```bash
    curl --location --request POST 'http://<URL>/api/v1/invoice' --form 'file=@"<Nome do arquivo>"'
   ```

***

## 🌐 URL DE ACESSO À API GEMINI

https://aistudio.google.com/u/0/apikey

***

## 🌐 ENDPOINT PUBLICADO NA AWS

https://odi0y86z78.execute-api.us-east-1.amazonaws.com/v1/invoice

***

## 📌 STATUS DO PROJETO
![Badge Em Desenvolvimento](http://img.shields.io/static/v1?label=STATUS&message=EM%20DESENVOLVIMENTO&color=blue&style=for-the-badge)

***

## 👥 AUTORES - SQUAD 4

- [Iago Ferreira Silva](https://github.com/Iago-Ferreira-Silva)  
- [Iara Rodrigues Beserra](https://github.com/iarabeserra)  
- [Vitória Iani Macedo Braga](https://github.com/viani234)  
- [José Guilherme Lino De Sá](https://github.com/GuilhermeLino3005)  
- [Carlos Eduardo Amaro De Sousa Franco De Sá](https://github.com/k4duzer4)