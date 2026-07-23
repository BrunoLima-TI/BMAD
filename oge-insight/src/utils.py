"""
Módulo de Utilitários para processamento de manifestações.

Contém funções para análise de sentimento (VADER), extração de tópicos
(CountVectorizer) e carregamento de CSV.
"""

import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from sklearn.feature_extraction.text import CountVectorizer

# Stopwords em português (fallback para quando NLTK não está disponível)
STOPWORDS_PT = {
    'a', 'à', 'às', 'o', 'os', 'as', 'e', 'é', 'ao', 'aos', 'àquele',
    'de', 'da', 'das', 'do', 'dos', 'dum', 'duma', 'duns', 'dunas',
    'em', 'no', 'na', 'nos', 'naquele', 'para', 'por', 'per', 'pelo',
    'pela', 'pelos', 'pelas', 'como', 'com', 'contra', 'entre', 'até',
    'desde', 'sem', 'sobre', 'sob', 'para', 'através', 'acima', 'abaixo',
    'que', 'qual', 'quais', 'quem', 'onde', 'como', 'porque', 'porquê',
    'se', 'senão', 'mas', 'ou', 'ora', 'já', 'só', 'também', 'tão',
    'muito', 'pouco', 'mais', 'menos', 'todo', 'toda', 'todos', 'todas',
    'este', 'esta', 'estes', 'estas', 'aquele', 'aquela', 'aqueles',
    'meu', 'minha', 'meus', 'minhas', 'seu', 'sua', 'seus', 'suas',
    'nosso', 'nossa', 'nossos', 'nossas', 'deles', 'delas', 'delas',
    'um', 'uma', 'uns', 'umas', 'isso', 'aquilo', 'este', 'esta',
    'ser', 'estar', 'ter', 'haver', 'fazer', 'dizer', 'poder', 'deve',
    'pode', 'vai', 'vem', 'faz', 'fiz', 'foi', 'são', 'tem', 'tinha',
    'há', 'haver', 'será', 'seria', 'faria', 'faria', 'poderia',
    'deve', 'deveria', 'precisa', 'precisamos', 'vamos', 'vocês',
    'nós', 'eu', 'tu', 'ele', 'ela', 'nos', 'vos', 'eles', 'elas',
    'me', 'te', 'se', 'lhe', 'nos', 'vos', 'os', 'as', 'lhes',
    'mim', 'ti', 'si', 'nós', 'vós', 'os', 'as', 'lhes',
    'que', 'quando', 'onde', 'como', 'porque', 'embora', 'apesar',
    'entanto', 'mas', 'não', 'nunca', 'nem', 'não', 'tampoco',
    'sim', 'não', 'ok', 'certo', 'bem', 'mal', 'hoje', 'ontem',
    'amanhã', 'agora', 'depois', 'antes', 'ainda', 'sempre', 'nunca',
    'raramente', 'frequentemente', 'possível', 'provavelmente',
    'talvez', 'claro', 'obviamente', 'naturalmente', 'realmente',
    'propriamente', 'especialmente', 'particularmente', 'geralmente',
    'normalmente', 'comumente', 'tipicamente', 'especificamente',
    'basicamente', 'fundamentalmente', 'essencialmente', 'principalmente',
    'sobretudo', 'acima', 'abaixo', 'próximo', 'distante', 'alto',
    'baixo', 'grande', 'pequeno', 'novo', 'velho', 'bom', 'ruim',
    'bom', 'boa', 'bons', 'boas', 'ruim', 'ruins', 'ruim',
    'certo', 'certa', 'certos', 'certas', 'errado', 'errada',
    'facil', 'difícil', 'fácil', 'rápido', 'lento', 'rápida',
    'lenta', 'rápidos', 'lentos', 'rápidas', ' lentas',
    'novo', 'nova', 'novos', 'novas', 'velho', 'velha', 'velhos',
    'velhas', 'grande', 'grandes', 'pequeno', 'pequena', 'pequenos',
    'pequenas', 'alto', 'alta', 'altos', 'altas', 'baixo', 'baixa',
    'baixos', 'baixas', 'útil', 'úteis', 'importante', 'importante',
    'interessante', 'interessantes', 'relevante', 'relevantes',
    'necessário', 'necessários', 'necessária', 'necessárias',
    'possível', 'possíveis', 'provável', 'prováveis', 'provavelmente',
    'talvez', 'certamente', 'obviamente', 'claramente', 'evidentemente',
    'aparentemente', 'supostamente', 'provavelmente', 'possivelmente',
    'inevitavelmente', 'inevitável', 'inevitáveis', 'inevitavelmente',
    'inevitávelmente', 'inevitávelmente', 'inevitávelmente'
}


def aplicar_vader(texto: str) -> dict:
    """
    Aplica análise de sentimento VADER a um texto.

    Args:
        texto: Texto da manifestação

    Returns:
        dict com:
            - compound: float (-1 a 1)
            - sentimento: str (POSITIVO, NEGATIVO, NEUTRO)
            - intensidade: int (1-5)

    Regras:
        - compound >= 0.05 → POSITIVO
        - compound <= -0.05 → NEGATIVO
        - else → NEUTRO
        - intensidade = round(abs(compound) * 5), clamped to 1-5
    """
    if not texto or not isinstance(texto, str):
        return {
            "compound": 0.0,
            "sentimento": "NEUTRO",
            "intensidade": 3
        }

    analyzer = SentimentIntensityAnalyzer()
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


def extrair_topicos(textos: list, min_df: int = 2) -> list:
    """
    Extrai tópicos (bigramas) mais frequentes de uma lista de textos.

    Args:
        textos: Lista de textos de manifestações
        min_df: Frequência mínima de documentos (default: 2)

    Returns:
        Lista de strings com os top 3 bigramas por texto, separados por "; "
    """
    if not textos or len(textos) == 0:
        return []

    # Garantir que todos os textos são strings
    textos_str = [str(t) if t is not None else "" for t in textos]

    # Usar stopwords PT
    stop_words = list(STOPWORDS_PT)

    vectorizer = CountVectorizer(
        ngram_range=(1, 2),
        stop_words=stop_words,
        min_df=min_df
    )

    try:
        tf = vectorizer.fit_transform(textos_str)
        feature_names = vectorizer.get_feature_names_out()
    except ValueError:
        # Se não houver features suficientes, retornar lista vazia
        return [""] * len(textos_str)

    result = []
    for i in range(len(textos_str)):
        # Get indices of non-zero features for this document
        feature_index = tf[i].nonzero()[1]
        # Get frequencies
        feature_freq = [(feature_names[idx], tf[i, idx]) for idx in feature_index]
        # Sort by frequency (descending)
        feature_freq.sort(key=lambda x: x[1], reverse=True)
        # Take top 3
        top_topics = [f[0] for f in feature_freq[:3]]
        result.append("; ".join(top_topics))

    return result


def carregar_csv(caminho: str) -> pd.DataFrame:
    """
    Carrega e valida um arquivo CSV de manifestações.

    Args:
        caminho: Caminho para o arquivo CSV

    Returns:
        DataFrame pandas com os dados

    Raises:
        ValueError: Se colunas obrigatórias (id, texto) estiverem faltando
        FileNotFoundError: Se o arquivo não existir
    """
    df = pd.read_csv(caminho, encoding='utf-8-sig')

    colunas_obrigatorias = ['id', 'texto']
    colunas_faltando = [c for c in colunas_obrigatorias if c not in df.columns]

    if colunas_faltando:
        raise ValueError(f"Colunas obrigatórias ausentes: {colunas_faltando}")

    return df


def anonimizar_texto(texto: str) -> str:
    """
    Anonimiza dados sensíveis em um texto.

    Args:
        texto: Texto a ser anonimizado

    Returns:
        Texto com dados sensíveis substituídos por placeholders
    """
    import re

    if not texto or not isinstance(texto, str):
        return texto

    # Substituir emails
    texto = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', texto)

    # Substituir telefones (com DDD, formato (XX) XXXX-XXXX ou XX XXXX-XXXX)
    texto = re.sub(r'\(\d{2}\)\s*\d{4,5}[-\s]?\d{4}', '[TELEFONE]', texto)
    texto = re.sub(r'\b\d{2}[-\s]\d{4,5}[-\s]\d{4}\b', '[TELEFONE]', texto)

    # Substituir CPF (11 dígitos consecutivos)
    texto = re.sub(r'\b\d{11}\b', '[CPF]', texto)

    # Substituir números de processo (20 dígitos)
    texto = re.sub(r'\b\d{20}\b', '[PROCESSO]', texto)

    return texto
