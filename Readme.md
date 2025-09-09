# Projeto 3 (Sprint 4, 5 e 6)

Avaliação das quarta, quinta e sexta sprints do Scholarship Compass UOL para formação em Inteligência Artificial para AWS.

## Visão Geral

### API que extrai informações de imagens de notas ou cupons fiscais, e as organiza em um bucket S3 com base em sua forma de pagamento

## 👥 Autores (Squad 5)
**João Matheus Alves Costa**

**Julio Cesar Morais Satyro**

**Ítalo Dias Dos Santos**

**Cauê Marques Martins Santos**

---
## Tecnologias Utilizadas
 
### Linguagem de Programação
 
- **Python 3.x:** Linguagem principal utilizada para desenvolvimento das funções Lambda e processamento de dados
 
### Serviços AWS
 
- **Amazon Textract:** Serviço de OCR para extração de texto de documentos e notas fiscais
- **AWS Lambda:** Computação serverless para execução do código de processamento
- **Amazon S3:** Armazenamento de arquivos e organização das notas fiscais processadas
- **Amazon API Gateway:** Interface para recebimento de requisições HTTP e upload de arquivos
- **Amazon CloudWatch:** Monitoramento e logging das execuções das funções Lambda
- **AWS CDK:** Infraestrutura como código para deploy automatizado da stack AWS
 
### Frameworks e Bibliotecas
 
- **SpaCy:** Biblioteca de NLP para processamento de linguagem natural e reconhecimento de entidades
- **pt_core_news_sm:** Modelo em português para o SpaCy
- **Boto3:** SDK da AWS para integração com serviços AWS
 
### IA Generativa
 
- **Google Gemini 1.5 Flash:** Modelo de linguagem para validação e correção dos dados extraídos
 

---
## 📂Estrutura de pastas

```
📂 projeto
├── 📂 assets
├── 📂 cdk
│   ├── 📂 cdk
│   ├── 📂 tests
│   ├── .gitignore
│   ├── README.md
│   ├── app.py
│   ├── cdk.json
│   ├── infra_stack.py
│   ├── requirements-dev.txt
│   ├── requirements.txt
│   └── source.bat
├── 📂 layer
    ├── spacy_layerv3.zip
├── 📂 src
│   ├── lambda_function.py
│   ├── llmGemini.py
│   ├── nlp_processor.py
│   ├── orgS3.py
│   ├── receberArquivo.py
│   └── textract.py

```
---

## Dificuldades Encontradas

- Fotos dos documentos fiscais com má qualidade impactam diretamente no desempenho do textract.
- Dificuldades para subir a layer necessária para rodar o projeto nas lambdas da AWS.
- Dificuldades iniciais para configurações do API Gateway para receber a imagem como form-data na requisição

---
# Como testar?


## 🚀 Pré-requisitos

Certifique-se de ter o seguinte instalado:

* **Node.js**: Para o AWS CDK CLI.
* **AWS CDK CLI**: `npm install -g aws-cdk`
* **Python 3.10+**
* **Docker**: Para a criação da Lambda Layer.
* **Conta AWS e credenciais configuradas**: Configure suas credenciais AWS no terminal (ex: `aws configure`).
* **Chave da API do Gemini**: https://aistudio.google.com/apikey

## ⚙️ Configuração

1.  **Clone o repositório:**
    ```bash
    git clone [https://github.com/Compass-pb-aws-2025-JUNHO/sprints-4-5-6-junho.git)
    cd sprints-4-5-6-junho
    ```

2. **Mude para a branch do squad-5**
    ```bash
    git switch squad-5
    ```

3.  **Coloque o terminal na pasta cdk:**
    ```bash
    cd cdk
    ```

4.  **Crie e ative o ambiente virtual Python:**
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate  # No Windows use `.venv\Scripts\activate`
    ```

5.  **Instale as dependências:**
    ```bash
    pip install -r requirements.txt
    ```

6.  **Configure a chave da API do Google:**
    Defina a variável de ambiente **`GOOGLE_API_KEY`** com sua chave de API.
    
    * **No Linux/macOS:**
        ```bash
        export GOOGLE_API_KEY="sua-chave-aqui"
        ```
    * **No Windows (PowerShell):**
        ```powershell
        $env:GOOGLE_API_KEY = "sua-chave-aqui"
        ```

## 🚀 Implantação

1.  **Prepare o CDK Toolkit (Uma vez por conta):**
    ```bash
    cdk bootstrap
    ```

2.  **Sintetize o template CloudFormation:**
    ```bash
    cdk synth
    ```

3.  **Implante a infraestrutura na AWS:**
    ```bash
    cdk deploy
    ```
    Confirme a implantação digitando `y` quando solicitado.

## 🔗 Endpoints da API

Após a implantação, o endpoint da API será exibido na saída do terminal. Ele terá o formato: 

`https://<api-id>.execute-api.<regiao>.amazonaws.com/prod/api/v1/invoice`.

Use este endpoint para enviar requisições **POST** com arquivos de imagem (como `multipart/form-data`) para processamento.

## Endpoint já publicado na AWS (Para teste sem CDK):

`https://o1280a5wsi.execute-api.us-east-1.amazonaws.com/api/v1/invoice`

---

## 🗑️ Limpeza

Para remover todos os recursos da sua conta AWS, execute:
```bash
cdk destroy
```
