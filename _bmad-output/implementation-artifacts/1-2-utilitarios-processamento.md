# Story 1.2: Utilitários de Processamento

Status: review

## Story

As a desenvolvedor,
I want um módulo `utils.py` com funções de análise de sentimento (VADER), extração de tópicos (CountVectorizer) e carregamento de CSV,
so that o pipeline de processamento possa reutilizar essas operações.

## Acceptance Criteria

1. **Given** um texto de manifestação
   **When** `aplicar_vader(texto)` é chamado
   **Then** retorna um dict com `compound` (float -1 a 1), `sentimento` (POSITIVO/NEGATIVO/NEUTRO) e `intensidade` (int 1-5)
   **And** compound >= 0.05 é POSITIVO, compound <= -0.05 é NEGATIVO, else NEUTRO
   **And** intensidade = round(abs(compound) * 5)

2. **Given** uma lista de textos de manifestações
   **When** `extrair_topicos(textos, min_df=2)` é chamado
   **Then** retorna uma lista de strings com os bigramas mais frequentes por texto, separados por "; "
   **And** usa CountVectorizer com ngram_range=(1,2) e stopwords em português do nltk

3. **Given** um caminho de arquivo CSV válido
   **When** `carregar_csv(caminho)` é chamado
   **Then** retorna um DataFrame pandas com validação das colunas obrigatórias (id, texto)
   **And** levanta ValueError se colunas obrigatórias estiverem faltando

## Tasks / Subtasks

- [ ] Criar arquivo `src/utils.py`
  - [ ] Implementar `aplicar_vader(texto: str) -> dict`
  - [ ] Implementar `extrair_topicos(textos: list, min_df=2) -> list`
  - [ ] Implementar `carregar_csv(caminho: str) -> pd.DataFrame`
- [ ] Instalar dependências: vaderSentiment, scikit-learn, nltk
- [ ] Baixar stopwords nltk em português
- [ ] Testar funções com casos de teste

## Dev Notes

### Dependências

- `vaderSentiment` — `from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer`
- `sklearn.feature_extraction.text` — `from sklearn.feature_extraction.text import CountVectorizer`
- `nltk.corpus` — `from nltk.corpus import stopwords` (nltk.download('stopwords'))
- `pandas` — `import pandas as pd`

### Detalhes de Implementação

**aplicar_vader(texto):**
```python
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

def aplicar_vader(texto):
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
    intensidade = max(1, min(5, intensidade))  # clamp 1-5
    
    return {
        "compound": compound,
        "sentimento": sentimento,
        "intensidade": intensidade
    }
```

**extrair_topicos(textos, min_df=2):**
```python
from sklearn.feature_extraction.text import CountVectorizer
from nltk.corpus import stopwords

def extrair_topicos(textos, min_df=2):
    stop_words = list(stopwords.words('portuguese'))
    vectorizer = CountVectorizer(
        ngram_range=(1, 2),
        stop_words=stop_words,
        min_df=min_df
    )
    # Fit and transform
    tf = vectorizer.fit_transform(textos)
    # Get feature names (bigrams/unigrams)
    feature_names = vectorizer.get_feature_names_out()
    
    # For each text, find top bigrams
    result = []
    for i, doc in enumerate(textos):
        # Get indices of non-zero features for this document
        feature_index = tf[i].nonzero()[1]
        # Sort by frequency
        feature_freq = [(feature_names[idx], tf[i, idx]) for idx in feature_index]
        feature_freq.sort(key=lambda x: x[1], reverse=True)
        # Take top 3
        top_topics = [f[0] for f in feature_freq[:3]]
        result.append("; ".join(top_topics))
    
    return result
```

**carregar_csv(caminho):**
```python
import pandas as pd

def carregar_csv(caminho):
    df = pd.read_csv(caminho, encoding='utf-8-sig')
    
    colunas_obrigatorias = ['id', 'texto']
    colunas_faltando = [c for c in colunas_obrigatorias if c not in df.columns]
    
    if colunas_faltando:
        raise ValueError(f"Colunas obrigatórias ausentes: {colunas_faltando}")
    
    return df
```

### Referências

- [Source: _bmad-output/planning-artifacts/epics.md#Story-1.2]
- [Source: _bmad-output/planning-artifacts/architecture/architecture-bmad-2026-07-21/ARCHITECTURE-SPINE-Bruno.md#AD-3]
- [Source: _bmad-output/planning-artifacts/architecture/architecture-bmad-2026-07-21/ARCHITECTURE-SPINE-Bruno.md#AD-5]

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- `src/utils.py` (NEW)
- `requirements.txt` (UPDATE — add vaderSentiment, scikit-learn, nltk)
