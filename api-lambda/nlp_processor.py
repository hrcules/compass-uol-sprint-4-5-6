import spacy
from spacy.matcher import Matcher

nlp = spacy.load("/opt/pt_core_news_sm")
matcher = Matcher(nlp.vocab)

# Palavras-chave
matcher.add("CONSUMIDOR_KEYWORD", [[{"LOWER": "consumidor"}], [{"LOWER": "cpf"}]])
matcher.add("CONSUMIDOR_NAO_IDENTIFICADO", [
   [{"LOWER": {"IN": ["consumidor", "cliente"]}}, {"LOWER": {"IN": ["não", "nao"]}}, {"LOWER": {"IN": ["identificado", "informado"]}}]
])
matcher.add("CNPJ_KEYWORD", [[{"LOWER": "cnpj"}]])

# Padrões de CPF/CNPJ
matcher.add("CPF", [[{"TEXT": {"REGEX": r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}"}}]])
matcher.add("CNPJ", [[{"TEXT": {"REGEX": r"\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}"}}]])

#Em processo...