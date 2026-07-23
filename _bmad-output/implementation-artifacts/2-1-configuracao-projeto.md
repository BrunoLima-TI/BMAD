# Story 2.1: Configuração do Projeto e Ambiente Streamlit

Status: ready-for-dev

## Story

As a desenvolvedor,
I want configurar o projeto com requirements.txt, .gitignore, .streamlit/config.toml e a estrutura de diretórios,
so that o ambiente esteja pronto para desenvolvimento.

## Acceptance Criteria

1. **Given** a raiz do projeto oge-insight/
   **When** a configuração é aplicada
   **Then** requirements.txt contém: streamlit, pandas, plotly, vaderSentiment, scikit-learn, nltk
   **And** .gitignore ignora data/raw/, data/processed/, __pycache__/, .venv/
   **And** .streamlit/config.toml define tema claro com primaryColor=#1B3A5C, backgroundColor=#F8FAFC, font=sans serif
   **And** assets/style.css é criado com regras CSS base para a aplicação
   **And** app/app.py existe com importações básicas e st.set_page_config

## Tasks / Subtasks

- [ ] Criar requirements.txt
- [ ] Criar .gitignore
- [ ] Criar .streamlit/config.toml
- [ ] Criar assets/style.css
- [ ] Criar app/app.py com estrutura básica
- [ ] Criar diretórios: app/, assets/, .streamlit/

## Dev Notes

### requirements.txt

```
streamlit>=1.30.0
pandas>=2.0.0
plotly>=5.18.0
vaderSentiment>=0.1.0
scikit-learn>=1.3.0
nltk>=3.8.0
```

### .streamlit/config.toml

```toml
[theme]
primaryColor = "#1B3A5C"
backgroundColor = "#F8FAFC"
secondaryBackgroundColor = "#F1F5F9"
textColor = "#1E293B"
font = "sans serif"
```

### app/app.py (estrutura inicial)

```python
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="OGE-Insight",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.title("OGE-Insight")
st.markdown("Plataforma de Análise de Sentimento e Temas")

# Carregar dados
@st.cache_data
def carregar_dados():
    try:
        return pd.read_csv('data/processed/manifestacoes_enriquecidas.csv', encoding='utf-8-sig')
    except FileNotFoundError:
        return None

df = carregar_dados()

if df is None:
    st.info("Nenhum dado processado encontrado. Execute o pipeline de processamento primeiro.")
else:
    st.success(f"✅ {len(df)} manifestações carregadas")
    st.dataframe(df.head())
```

### assets/style.css

```css
/* Estilos base para OGE-Insight */
.main .block-container {
    padding: 1.5rem;
}

/* Cards */
.card {
    background: white;
    border-radius: 0.75rem;
    padding: 1rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    border: 1px solid #e2e8f0;
}

/* Badges */
.badge {
    display: inline-block;
    padding: 0.25rem 0.625rem;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 500;
}

.badge-critical { background: #fef2f2; color: #dc2626; border: 1px solid #fecaca; }
.badge-warning { background: #fffbeb; color: #f59e0b; border: 1px solid #fed7aa; }
.badge-success { background: #f0fdf4; color: #16a34a; border: 1px solid #bbf7d0; }
.badge-info { background: #f0f9ff; color: #0ea5e9; border: 1px solid #bae6fd; }
.badge-neutral { background: #f8fafc; color: #64748b; border: 1px solid #e2e8f0; }
```

### Referências

- [Source: _bmad-output/planning-artifacts/epics.md#Story-2.1]
- [Source: _bmad-output/planning-artifacts/architecture/architecture-bmad-2026-07-21/ARCHITECTURE-SPINE-Bruno.md#Estrutura-de-diretórios]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/DESIGN_Bruno.md#Brand-&-Style]

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- `requirements.txt` (NEW)
- `.gitignore` (NEW)
- `.streamlit/config.toml` (NEW)
- `assets/style.css` (NEW)
- `app/app.py` (NEW)
