# Projeto 3 (Sprint 4, 5 e 6)

Avaliação das quarta, quinta e sexta sprints do Scholarship Compass UOL para formação em Inteligência Artificial para AWS.

## 👥 Autores (Squad 5)
**João Matheus Alves Costa**

**Julio Cesar Morais Satyro**

**Ítalo Dias Dos Santos**

**Cauê Marques Martins Santos**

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
