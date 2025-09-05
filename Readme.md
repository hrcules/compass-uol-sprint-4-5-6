<div align="center"><a name="readme-top"></a>
  
  # Projeto 3 (Sprints 4, 5 e 6) - Leitor de Notas Fiscais </br>
  Avaliação das Sprints 4, 5 e 6 do Scholarship Compass UOL para formação em Inteligência Artificial para AWS. </br>
  Desenvolvido pelo Squad 1
  
</div>

</br>

<details>
  <summary>
    <kbd>
      Sumário
    </kbd>
  </summary>

  #### Sumário
  - [🔍 Visão Geral](#-visão-geral)
  - [💼 Tecnologias Utilizadas](#-tecnologias-utilizadas)
  - [📂 Estrutura de Pastas](#-estrutura-de-pastas)
  - [🔧 Funcionalidades](#-funcionalidades)
  - [ℹ️ Como usar a aplicação](#-como-usar-a-aplicação)
  - [🔗 URL para acessar a API](#-url-para-acessar-a-api)
  - [🧑‍💻 Desenvolvimento do Projeto](#-desenvolvimento-do-projeto)
  - [🤯 Dificuldades Encontradas](#-dificuldades-encontradas)
  - [👥 Integrantes do Squad](#-integrantes-do-squad)
</details>


## 🔍 Visão Geral

API para leitura de imagens de notas fiscais e armazenamento do seu resultado em um Bucket S3.

<div align="right">
  <a href="#readme-top" style="text-decoration: none;">
    <kbd>VOLTAR AO TOPO</kbd>
  </a>
</div>

</br>

## 💼 Tecnologias Utilizadas

  - ```Python 3.13```
  - ```AWS Lambda```
  - ```AWS S3```
  - ```AWS API Gateway```
  - ```AWS Textract```
  - ```AWS CloudWatch```
  - ```Gemini SDK```

<div align="right">
  <a href="#readme-top" style="text-decoration: none;">
    <kbd>VOLTAR AO TOPO</kbd>
  </a>
</div>

</br>

## 📂 Estrutura de Pastas

```
┌─ app
│  ├─ core
│  │  ├─ nfe_constants.py
│  │  ├─ nfe_extraction_pipeline.py
│  │  └─ nfe_utils.py
│  ├─ processors
│  │  ├─ llm_processor.py
│  │  └─ nlp_processor.py
│  ├─ services
│  │  ├─ s3_service.py
│  │  └─ textract_service.py
│  ├─ logger.py
│  └─ main.py
├─ assets
│  ├─ NFs.zip
│  └─ sprints_4-5-6.jpg
├─ aws_setup
│  ├─ api_gateway
│  │  └─ setup_api_gateway.sh
│  ├─ lambda
│  │  ├─ attach_layer.sh
│  │  ├─ generate_lambda_role.sh
│  │  └─ setup_lambda.sh
│  ├─ s3
│  │  └─ create_bucket.py
│  ├─ setup.sh
│  └─ squad1-projeto3-layer.zip
├─ lambda_function.py
├─ requirements.txt
└─ run_local.sh
```

<div align="right">
  <a href="#readme-top" style="text-decoration: none;">
    <kbd>VOLTAR AO TOPO</kbd>
  </a>
</div>

</br>

## 🔧 Funcionalidades

  - Processamento de dados de uma NFE via OCR
  - Extração dos dados estruturados usando NLP e IA
  - Organização automática dos arquivos no S3 por forma de pagamento
  - Configuração interativa das depedências do projeto

<div align="right">
  <a href="#readme-top" style="text-decoration: none;">
    <kbd>VOLTAR AO TOPO</kbd>
  </a>
</div>

</br>

## ℹ️ Como usar a aplicação

  ### 1️⃣ Obtenha sua API Key do Google
  Acesse por [este link](https://aistudio.google.com/u/0/apikey).

  ### 2️⃣ Clone o repositório
  ```
  git clone https://github.com/Compass-pb-aws-2025-JUNHO/sprints-4-5-6-junho.git
  ```

  ### 3️⃣ Acesse a pasta do projeto
  ```
  cd sprints-4-5-6-junho
  ```

  ### 4️⃣ Acesse a branch 'squad-1'
  ```
  git checkout squad-1
  ```

  ### 5️⃣ Inicie o projeto

  > \[!NOTE]
  >
  > - Caso esteja utilizando Windows, certifique-se de ter o pacote ```zip``` instalado e utilize o Git Bash para iniciar os scripts Bash.
  > - Para o deploy da AWS é importante que você já tenha configurado o SSO usando ```aws configure sso```

  - **Para rodar localmente use:**
  ```bash
  ./run_local.sh
  ```
  - **Para fazer deploy na AWS**:
  ```bash
  ./aws_setup/setup.sh
  ```
  ### 6️⃣ Teste a API:
  ```
  # Exemplo
  curl --location --request POST 'http://<URL>/api/v1/invoice' --form 'file=@"<nome_arquivo>"'
  ```

<div align="right">
  <a href="#readme-top" style="text-decoration: none;">
    <kbd>VOLTAR AO TOPO</kbd>
  </a>
</div>

</br>

## 🧑‍💻 Desenvolvimento do Projeto

  O desenvolvimento do projeto foi realizado em etapas. Inicialmente, começamos com a análise de OCR das imagens utilizando o Textract, que nos retornou a extração dos dados brutos das notas fiscais. Após essa etapa, começamos a programação do código para extração de dados estruturados, utilizando técnicas de Processamento de Linguagem Natural (NLP) para organizar e interpretar as informações extraídas.

  Em seguida, a integração do Gemini AI foi implementada para complementar os dados que não puderam ser identificados durante a análise com o NLP. Por fim, a função Lambda foi responsável por consolidar e retornar o resultado final, unindo as informações extraídas por OCR, organizadas pelo NLP e aprimoradas pela IA.

<div align="right">
  <a href="#readme-top" style="text-decoration: none;">
    <kbd>VOLTAR AO TOPO</kbd>
  </a>
</div>

</br>

## 🤯 Dificuldades Encontradas

  1. **Extração e Estruturação com NLP**: Como o modelo que usamos do Textract foi treinado com notas fiscais americanas, alguns campos não eram bem identificados ou tinham dados incorretos.

  2. **Problemas com a Integração com IA**: Como a IA depende de estatísticas para tomar decisões, ela nem sempre fazia a identificação correta, gerando resultados errados. Precisamos ajustar o prompt várias vezes e, no meio do desenvolvimento, decidimos trocar a Titan AI pela Gemini AI para melhorar a precisão nos dados identificados.

<div align="right">
  <a href="#readme-top" style="text-decoration: none;">
    <kbd>VOLTAR AO TOPO</kbd>
  </a>
</div>

</br>

## 🔗 URL para acessar a API

  Link: https://d4w8jwrlqc.execute-api.us-east-1.amazonaws.com/api/v1/invoice

<div align="right">
  <a href="#readme-top" style="text-decoration: none;">
    <kbd>VOLTAR AO TOPO</kbd>
  </a>
</div>

</br>

## 👥 Integrantes do Squad

 - [Ana Beatriz Viana](https://github.com/naatrz)
 - [Cleberson França](https://github.com/Clebers0n)
 - [Clara Lima](https://github.com/clauriss)
 - [Lucas Oliveira](https://github.com/Lukasdevoli)
 - [Vitório Rufino](https://github.com/Vitoriokaua)

<div align="right">
  <a href="#readme-top" style="text-decoration: none;">
    <kbd>VOLTAR AO TOPO</kbd>
  </a>
</div>
