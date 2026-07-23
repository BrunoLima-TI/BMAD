import re
import hashlib
from datetime import datetime
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from sklearn.feature_extraction.text import CountVectorizer
from nltk.corpus import stopwords

_analyzer = None


def _get_analyzer():
    global _analyzer
    if _analyzer is None:
        _analyzer = SentimentIntensityAnalyzer()
    return _analyzer


def aplicar_vader(texto):
    if not isinstance(texto, str) or not texto.strip():
        return {
            "compound": 0.0,
            "sentimento": "NEUTRO",
            "intensidade": 1
        }

    analyzer = _get_analyzer()
    scores = analyzer.polarity_scores(texto)
    compound = scores['compound']

    if compound >= 0.05:
        sentimento = "POSITIVO"
    elif compound <= -0.05:
        sentimento = "NEGATIVO"
    else:
        sentimento = "NEUTRO"

    intensidade = round(abs(compound) * 5)
    intensidade = max(1, min(5, intensidade))

    return {
        "compound": compound,
        "sentimento": sentimento,
        "intensidade": intensidade
    }


def extrair_topicos(textos, min_df=2):
    if not textos or len(textos) == 0:
        return []

    textos = [str(t) if pd.notna(t) else "" for t in textos]

    try:
        stop_words = list(stopwords.words('portuguese'))
    except LookupError:
        import nltk
        nltk.download('stopwords', quiet=True)
        stop_words = list(stopwords.words('portuguese'))

    vectorizer = CountVectorizer(
        ngram_range=(1, 2),
        stop_words=stop_words,
        min_df=min_df
    )

    tf = vectorizer.fit_transform(textos)
    feature_names = vectorizer.get_feature_names_out()

    result = []
    for i, doc in enumerate(textos):
        feature_index = tf[i].nonzero()[1]
        feature_freq = [(feature_names[idx], tf[i, idx]) for idx in feature_index]
        feature_freq.sort(key=lambda x: x[1], reverse=True)
        top_topics = [f[0] for f in feature_freq[:3]]
        result.append("; ".join(top_topics))

    return result


def carregar_csv(caminho):
    df = pd.read_csv(caminho, encoding='utf-8-sig')

    colunas_obrigatorias = ['id', 'texto']
    colunas_faltando = [c for c in colunas_obrigatorias if c not in df.columns]

    if colunas_faltando:
        raise ValueError(f"Colunas obrigatórias ausentes: {colunas_faltando}")

    return df


def anonimizar_texto(texto):
    if not isinstance(texto, str):
        return texto

    texto = re.sub(
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        '[EMAIL]', texto
    )

    texto = re.sub(r'\b\d{11}\b', '[CPF]', texto)

    texto = re.sub(r'\b\d{2}[-\s]?\d{4,5}[-\s]?\d{4}\b', '[TELEFONE]', texto)

    texto = re.sub(r'\b\d{20}\b', '[PROCESSO]', texto)

    return texto


def calcular_hash_texto(texto):
    if not isinstance(texto, str):
        texto = str(texto)
    return hashlib.sha256(texto.encode('utf-8')).hexdigest()


def calcular_score_risco(row):
    base = row.get('intensidade', 3)
    if row.get('sentimento') == 'NEGATIVO':
        base *= 2
    return base
