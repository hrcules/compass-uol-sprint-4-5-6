# Projeto 3 (Sprint 4, 5 e 6) - Squad 3

## 📋 Sobre

Este projeto foi desenvolvido como parte da Sprint 4, 5 e 6 do programa de formação em Inteligência Artificial, promovido pela Compass UOL com a AWS.

O objetivo foi criar uma API REST em Python, executada via AWS Lambda, capaz de receber uma imagem de nota fiscal eletrônica (simplificada), armazená-la em um bucket S3, processá-la com o Amazon Textract e aplicar técnicas de NLP para identificar os principais elementos.

Para refinamento e padronização dos dados extraídos, foi utilizada a API do Gemini (Google AI), que retorna as informações estruturadas em formato JSON.

As notas são classificadas em pastas distintas no S3 (dinheiro ou outros) de acordo com a forma de pagamento. Os resultados e logs são monitorados com o CloudWatch.

-----

## ⚡ Funcionalidades

  - Processamento automático de notas fiscais via OCR.
  - Extração de dados estruturados usando Textract e IA.
  - Organização automática de arquivos no S3 por forma de pagamento.
  - API REST para upload e processamento de documentos.

-----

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

-----

## 🏗️ Arquitetura

  - **Lambda Function**: Processamento serverless.
  - **API Gateway**: Endpoint REST.
  - **S3**: Armazenamento de arquivos.
  - **Textract**: OCR para extração de texto.
  - **Gemini AI**: Refinamento de dados extraídos.

-----

## 🗂️ Estrutura do S3

```
bucket/
├── temp/         # Arquivos temporários
├── etc/          # Configurações e logs
└── NF/
    ├── Dinheiro/   # PIX e dinheiro
    └── Outros/     # Cartão e outros métodos
```

-----

## 🚀 Como Rodar o Projeto

### 📋 Pré-requisitos

**Obrigatórios:**
- **Conta AWS** com permissões de administrador
- **Python 3.9+** instalado
- **AWS CLI** configurado
- **SAM CLI** instalado

**Configurar credenciais AWS:**
```bash
# Opção 1: Credenciais diretas
aws configure

# Opção 2: SSO 
aws configure sso

# Verificar se está funcionando
aws sts get-caller-identity
```

**Instalar SAM CLI:**
- Windows/Linux/Mac: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html

**Chave API do Gemini :**
1. Acesse: https://aistudio.google.com/apikey
2. Faça login com sua conta Google
3. Clique em "Create API Key"
4. Copie a chave gerada
5. Cole quando solicitado durante o `python setup.py`

> **Nota:** Sem a chave do Gemini, o sistema usará apenas spaCy para extração (menos preciso).

### ⚡ Agora só rodar clonar nosso projeto!

```bash
git clone -b squad-3 https://github.com/Compass-pb-aws-2025-JUNHO/sprints-4-5-6-junho.git
cd sprints-4-5-6-junho
pip install -r requirements.txt
python setup.py
```

**Ao final do setup, você receberá:**
```
[API] https://sua-api-unica.execute-api.us-east-1.amazonaws.com/squad3/api/v1/invoice

[TESTE] Para testar via Postman:
POST: https://sua-api-unica.execute-api.us-east-1.amazonaws.com/squad3/api/v1/invoice
Body: form-data, Key: file (File), Value: selecionar nota fiscal
```

> **Use SUA URL específica** que aparecerá no final do setup para testar!

### 📤 Testando nossa API

Use a URL de saída (`ApiEndpoint`) para enviar uma nota fiscal para processamento.

- #### Linux/MacOS
```bash
curl --location 'https://iezayfv3vj.execute-api.us-east-1.amazonaws.com/squad3/api/v1/invoice' \
--form 'file=@"/caminho/para/sua/nota_fiscal.png"'
 ```

- #### Windows via CMD
```bash
curl --location 'https://iezayfv3vj.execute-api.us-east-1.amazonaws.com/squad3/api/v1/invoice' ^
--form 'file=@"/caminho/para/sua/nota_fiscal.png"'
 ```

- #### Windows via Powershell
```bash
curl --location 'https://iezayfv3vj.execute-api.us-east-1.amazonaws.com/squad3/api/v1/invoice' `
--form 'file=@"/caminho/para/sua/nota_fiscal.png"'
```

-----

#### 📱 Testando via Postman
 
1. **Abra o Postman** e crie uma nova requisição
2. **Método**: Selecione `POST`
3. **URL**: Cole sua URL específica da API
   ```
   https://sua-api-unica.execute-api.us-east-1.amazonaws.com/squad3/api/v1/invoice
   ```
4. **Body**:
   - Selecione `form-data`
   - **Key**: `file` (tipo: File)
   - **Value**: Selecione uma nota fiscal (.jpg, .png, .pdf)
5. **Enviar**: Clique em `Send`

-----

## ✅ Formato de Saída

Após o processamento bem-sucedido, a API retornará o status `201 Created` e um corpo JSON com os dados extraídos da nota fiscal, conforme o exemplo abaixo:

```json
{
    "nome_emissor": "<nome-fornecedor>",
    "CNPJ_emissor": "00.000.000/0000-00",
    "endereco_emissor": "<endereco-fornecedor>",
    "CNPJ_CPF_consumidor": "000.000.000-00",
    "data_emissao": "00/00/0000",
    "numero_nota_fiscal": "123456",
    "serie_nota_fiscal": "123",
    "valor_total": "0000.00",
    "forma_pgto": "<dinheiro/pix/outros>"
}
```

-----

## 🛠️ Tecnologias

  - **Python 3.x**
  - **AWS Lambda, S3, Textract**
  - **spaCy** (processamento de linguagem natural)
  - **Google Gemini AI**
  - **Boto3** (SDK AWS)

-----

## 📈 Logs e Monitoramento

  - Logs estruturados com prefixos por módulo.
  - CloudWatch Logs automático.
  - Rastreamento de Request ID.
  - Tratamento de exceções com stack trace.

-----

## ⚠️ Dificuldades Encontradas

- Configuração de Layers personalizadas
- Configuração correta de variáveis de ambiente na Lambda (S3_BUCKET_NAME e GOOGLE_API_KEY)
- Configuração do API Gateway para aceitar uploads multipart/form-data
- Ajuste de timeout (120s) e memória (1024MB) da Lambda para processamento adequado
- Gerenciamento de buckets separados (na parte do deploy via SAM)
- Configuração da chave API do Gemini para extração precisa de dados

-----

## 👥 AUTORES - SQUAD 3

  - [Cláudio Crispim Campos Júnior](https://github.com/claudi0jr)
  - [Hercules da Costa Silva Filho](https://github.com/hrcules)
  - [Lucas Marcelino Lima Gomes](https://github.com/lucasmlg1)
  - [Paulo Jose Ribeiro Souza](https://github.com/paulobsouza)
