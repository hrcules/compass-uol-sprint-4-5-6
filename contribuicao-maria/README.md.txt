# Deploy com SAM - Maria

**Squad:** 2  
**Sprint:** 4-5-6 Junho 2025  
**Programa:** Compass PB AWS

## O que eu fiz

Peguei o código que a gente fez na squad e criei uma versão que pode ser deployada automaticamente na AWS usando SAM. Basicamente, agora qualquer pessoa pode subir nosso projeto na AWS com só 2 comandos.

## Por que isso é útil

Antes: Para colocar o código no ar, tinha que criar bucket S3, função Lambda, API Gateway, configurar permissões... tudo manualmente no console da AWS. Demorava horas e era fácil esquecer algo.

Agora: Só roda `sam build` e `sam deploy`. Pronto. Tudo criado automaticamente.

## O que tem na pasta

```
contribuicao-maria/
├── src/                    # Nosso código da squad (copiado igual)
│   ├── main.py             # Arquivo principal 
│   ├── multipart_utils.py  # Upload de arquivos
│   ├── s3_utils.py         # Salvar no S3
│   ├── textract_process.py # Ler texto da imagem
│   ├── llm_process.py      # Gemini AI
│   └── requirements.txt    # Bibliotecas que precisa
├── template.yaml           # "Receita" da infraestrutura
├── samconfig.toml          # Configurações 
└── README.md               # Este arquivo
```

## Como usar

### Antes de começar:
- Instalar AWS CLI e configurar com suas credenciais
- Instalar SAM CLI 
- Ter uma chave do Gemini AI

### Passos:
1. Editar `samconfig.toml` e colocar sua chave do Gemini
2. Rodar `sam build` 
3. Rodar `sam deploy --guided` (primeira vez) ou só `sam deploy`
4. Copiar a URL que aparecer no final

### Ver se deu certo:
```bash
sam logs -n InvoiceProcessorFunction --tail
```

## O que a AWS cria automaticamente

- **Lambda Function**: Roda nosso código quando alguém faz upload
- **S3 Bucket**: Guarda os arquivos das notas fiscais  
- **API Gateway**: URL para receber uploads
- **Permissões**: Lambda pode acessar S3 e Textract
- **Logs**: Para debug quando der problema

## Problemas que resolvi

1. **Encoding**: Arquivos tinham acentos que davam erro na AWS. Tirei todos.
2. **Timeout**: 5 minutos não bastava. Coloquei 15 minutos.
3. **CORS**: API não aceitava uploads. Configurei direito.
4. **Dependências**: requirements.txt com versões certas.

## Para que serve

Agora qualquer pessoa da squad (ou professor) pode testar nosso projeto na AWS sem precisar configurar nada manualmente. É só clonar, configurar a chave do Gemini e fazer deploy.

Também dá para usar em apresentações, mostrar funcionando de verdade na nuvem.

## Aprendizados

- SAM é muito mais fácil que configurar tudo manual
- AWS Lambda tem algumas pegadinhas com encoding
- Documentar bem é importante para outros conseguirem usar
- Infraestrutura como código é o futuro

---
*Desenvolvido durante as sprints 4-5-6 do Compass PB AWS 2025*