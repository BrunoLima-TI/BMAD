---
name: OGE-Insight MVP
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: pipeline em camadas (ingestão → processamento → visualização)
scope: MVP da Plataforma OGE-Insight — CSV + VADER + Streamlit
status: final
created: "2026-07-21"
updated: "2026-07-21"
binds: []
sources:
  - "_bmad-output/planning-artifacts/prds/prd-bmad-2026-07-15/prd.md"
  - "_bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/EXPERIENCE.md"
  - "_bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/DESIGN.md"
companions: []
---

# Architecture Spine — OGE-Insight MVP

## Design Paradigm

**Pipeline em camadas** — três etapas sequenciais e independentes que se comunicam exclusivamente via arquivos CSV:

```
[CSV Bruto] → Ingestão → [CSV Normalizado] → Processamento → [CSV Enriquecido] → Visualização (Streamlit)
```

Cada camada é um script Python standalone. Sem acoplamento, sem fila, sem banco, sem API. CSV é o contrato e o estado.

| Camada | Diretório | Script | O que faz |
|--------|-----------|--------|-----------|
| Ingestão | `src/` | `ingestao.py` | Valida CSV, normaliza colunas, escreve em `data/raw/` |
| Processamento | `src/` | `processamento.py` | Lê `data/raw/`, aplica VADER + regras léxicas + tópicos, escreve `data/processed/` |
| Visualização | `app/` | `app.py` | Streamlit lê `data/processed/` e renderiza 4 abas |

Dependência estrita de direção — scripts apontam para baixo na cadeia de utilidades, nunca lateralmente para outro script de pipeline:

```mermaid
flowchart LR
    subgraph Pipeline
        A[ingestao.py] -->|data/raw/| B[processamento.py]
        B -->|data/processed/| C[app.py]
    end
    subgraph Lib
        D[regras.py]
        E[utils.py]
    end
    A --> E
    B --> D
    B --> E
    C --> E
```

## Invariants & Rules

### AD-1 — CSV como contrato entre camadas

- **Binds:** `all`
- **Prevents:** Dois times/admins escolherem formatos de arquivo ou schemas incompatíveis entre ingestão e processamento, ou entre processamento e visualização.
- **Rule:** Toda comunicação entre camadas usa CSV. Schema de entrada fixo (`id`, `texto`, `data`, `orgao`, `municipio`, `canal`, `tipologia_declarada`). Schema de saída fixo = entrada + colunas enriquecidas (`sentimento`, `intensidade`, `tipologia_sugerida`, `topicos`, `score_compound`). Qualquer nova coluna é append-only — colunas existentes nunca são renomeadas ou removidas.

### AD-2 — Pipelines rodam standalone, sem orquestrador

- **Binds:** `src/ingestao.py`, `src/processamento.py`
- **Prevents:** Dependência de Airflow, cron, ou qualquer scheduler. Um dev precisar subir infra só para testar uma etapa.
- **Rule:** Cada script de pipeline roda via `python src/script.py`. Nenhum script de pipeline importa outro script de pipeline. A sequência é manual: `python src/ingestao.py && python src/processamento.py && streamlit run app/app.py`.

### AD-3 — VADER + regras léxicas, sem ML treinado

- **Binds:** `src/regras.py`, `src/processamento.py`
- **Prevents:** Dois devs implementarem classificações diferentes (um rule-based, outro ML) que produzem resultados incompatíveis.
- **Rule:** Sentimento via VADER (compound score: >= 0.05 positivo, <= -0.05 negativo, else neutro). Intensidade = `round(abs(compound) * 5)`. Tipologia via dicionário de palavras-chave em `src/regras.py`. Tópicos via `sklearn.feature_extraction.text.CountVectorizer` com bigramas + stopwords PT + `min_df=2`. Sem fine-tuning, sem rede neural, sem API externa.

### AD-4 — Streamlit single-page com 4 abas

- **Binds:** `app/app.py`
- **Prevents:** Cada aba virar uma aplicação separada com navegação inconsistente.
- **Rule:** `app.py` usa `st.tabs(["Fila do Analista", "Visão do Gestor", "Visão Estratégica", "Meu Órgão"])`. Dados carregados uma vez via `@st.cache_data` e compartilhados via `st.session_state['df']`. Tema configurado em `.streamlit/config.toml`.

### AD-5 — Dependências estritas de módulo

- **Binds:** `all`
- **Prevents:** Importação circular ou acoplamento indevido entre módulos.
- **Rule:** Apenas as seguintes importações são permitidas:
  - `regras.py` → zero dependências (dicionários + funções puras)
  - `utils.py` → pandas, nltk, vaderSentiment, sklearn
  - `ingestao.py` → utils.py
  - `processamento.py` → regras.py, utils.py
  - `app.py` → utils.py (apenas `carregar_csv`)

## Consistency Conventions

| Concern | Convention |
|---------|------------|
| Naming (arquivos) | `src/` para scripts de pipeline, `app/` para Streamlit, `data/` para CSVs. Snake case para arquivos `.py` |
| IDs de manifestação | Mantidos do CSV original (string). Nunca gerar novo ID |
| Datas | ISO 8601 (`YYYY-MM-DD`) como string. Converter para datetime no pandas só para agregação |
| Sentimento | String uppercase: `POSITIVO`, `NEGATIVO`, `NEUTRO` |
| Intensidade | Inteiro 1-5 |
| Tópicos | String com bigramas separados por `; ` — ex.: `"falta medicamento; saúde pública"` |
| Score VADER | Float -1 a 1, coluna `score_compound` |
| Encoding CSV | UTF-8 com BOM |
| Config Streamlit | `.streamlit/config.toml` — não usar `st.set_page_config` inline |
| CSS customizado | `assets/style.css` — carregado via `with open("assets/style.css") as f: st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)` |

## Stack

| Name | Version |
|------|---------|
| Python | 3.14 |
| Streamlit | última estável |
| vaderSentiment | última estável |
| pandas | última estável |
| plotly | última estável |
| scikit-learn | última estável |
| nltk | última estável (apenas stopwords + VADER) |

## Structural Seed

```
oge-insight/
├── src/
│   ├── ingestao.py          # Valida + normaliza CSV → data/raw/
│   ├── processamento.py     # VADER + regras + tópicos → data/processed/
│   ├── regras.py             # Dicionário TIPOLOGIA_KEYWORDS + classificar_tipologia()
│   └── utils.py              # carregar_csv(), aplicar_vader(), extrair_topicos()
├── app/
│   └── app.py                # Streamlit com 4 abas
├── data/
│   ├── raw/                  # CSV validado (gitignored)
│   └── processed/            # CSV enriquecido (gitignored)
├── assets/
│   └── style.css             # Custom CSS para Streamlit
├── .streamlit/
│   └── config.toml           # Tema claro + font
├── requirements.txt
├── .gitignore
└── README.md
```

## Deferred

| Item | Motivo | Revisitar quando |
|------|--------|------------------|
| **Autenticação** | MVP roda local, sem multi-usuário | MVP for deployado para múltiplos usuários |
| **Upload de CSV pela UI** | MVP espera CSV manual em `data/raw/` | UX pedir drag-and-drop no Streamlit |
| **Persistência de feedback (confirmar/corrigir)** | MVP é read-only — sem escrita de feedback | Analistas pedirem para salvar correções |
| **Testes automatizados** | MVP é protótipo de aprendizado | Projeto for promovido a produção |
| **Deploy** | MVP roda `streamlit run` local | Precisar compartilhar com outras pessoas |
| **Cache de embeddings** | Volume pequeno (centenas de manifestações) | Dataset exceder 10k registros |
