# Story 1.4: Pipeline de Enriquecimento

Status: ready-for-dev

## Story

As a analista,
I want um script `processamento.py` que leia o CSV normalizado, aplique VADER + regras léxicas + tópicos e gere um CSV enriquecido,
so that eu tenha manifestações classificadas automaticamente.

## Acceptance Criteria

1. **Given** o arquivo `data/raw/manifestacoes_normalizado.csv` existe
   **When** `python src/processamento.py` é executado
   **Then** cada manifestação recebe: tipologia_sugerida, score_compound, sentimento, intensidade, topicos
   **And** o resultado é salvo em `data/processed/manifestacoes_enriquecidas.csv`
   **And** o CSV de saída contém todas as colunas de entrada + as novas colunas enriquecidas

2. **Given** uma manifestação tem tipologia_declarada no CSV de entrada
   **When** a classificação por regras não encontra matches
   **Then** tipologia_sugerida usa o valor de tipologia_declarada como fallback

3. **Given** o processamento é concluído
   **When** o script termina
   **Then** exibe: "Processamento concluído. N manifestações enriquecidas em Xs."

## Tasks / Subtasks

- [ ] Criar arquivo `src/processamento.py`
  - [ ] Carregar CSV de `data/raw/manifestacoes_normalizado.csv`
  - [ ] Aplicar VADER para sentimento e intensidade
  - [ ] Aplicar regras léxicas para tipologia (com fallback)
  - [ ] Extrair tópicos via CountVectorizer
  - [ ] Adicionar colunas de auditoria (versao_modelo, timestamp, hash)
  - [ ] Salvar em `data/processed/manifestacoes_enriquecidas.csv`
- [ ] Criar diretório `data/processed/` se não existir
- [ ] Testar pipeline completo

## Dev Notes

### Dependências

- `src/regras.py` — `from regras import classificar_tipologia, TIPOLOGIA_KEYWORDS`
- `src/utils.py` — `from utils import aplicar_vader, extrair_topicos, carregar_csv`
- `pandas` — `import pandas as pd`
- `hashlib` — para hash SHA256
- `datetime` — para timestamp
- `time` — para medição de tempo

### Detalhes de Implementação

```python
import os
import time
import hashlib
from datetime import datetime
import pandas as pd
from utils import aplicar_vader, extrair_topicos, carregar_csv
from regras import classificar_tipologia

VERSAO_MODELO = "v1.0.0"

def processar_manifestacao(row):
    """Processa uma única manifestação e retorna colunas enriquecidas."""
    texto = row.get('texto', '')
    
    # VADER para sentimento
    vader_result = aplicar_vader(texto)
    
    # Regras léxicas para tipologia
    tipologia = classificar_tipologia(texto)
    
    # Fallback para tipologia_declarada
    if tipologia == "Nao Classificado" and 'tipologia_declarada' in row and pd.notna(row.get('tipologia_declarada')):
        tipologia = row['tipologia_declarada']
    
    return pd.Series({
        'tipologia_sugerida': tipologia,
        'score_compound': vader_result['compound'],
        'sentimento': vader_result['sentimento'],
        'intensidade': vader_result['intensidade'],
        'topicos': ''  # Será preenchido em lote abaixo
    })

def main():
    inicio = time.time()
    
    # Carregar CSV normalizado
    df = carregar_csv('data/raw/manifestacoes_normalizado.csv')
    
    # Processar cada manifestação
    resultados = df.apply(processar_manifestacao, axis=1)
    df = pd.concat([df, resultados], axis=1)
    
    # Extrair tópicos em lote (mais eficiente)
    textos = df['texto'].fillna('').tolist()
    topicos = extrair_topicos(textos, min_df=2)
    df['topicos'] = topicos
    
    # Colunas de auditoria
    df['versao_modelo'] = VERSAO_MODELO
    df['timestamp_processamento'] = datetime.now().isoformat()
    df['hash_texto'] = df['texto'].apply(lambda x: hashlib.sha256(str(x).encode()).hexdigest())
    
    # Criar diretório e salvar
    os.makedirs('data/processed', exist_ok=True)
    df.to_csv('data/processed/manifestacoes_enriquecidas.csv', index=False, encoding='utf-8-sig')
    
    tempo = time.time() - inicio
    print(f"Processamento concluído. {len(df)} manifestações enriquecidas em {tempo:.1f}s.")

if __name__ == "__main__":
    main()
```

### Colunas de Saída

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `tipologia_sugerida` | string | Classe de tipologia (DENUNCIA, RECLAMACAO, etc.) |
| `score_compound` | float | Score VADER (-1 a 1) |
| `sentimento` | string | POSITIVO, NEGATIVO, NEUTRO |
| `intensidade` | int | 1-5 |
| `topicos` | string | Bigramas separados por "; " |
| `versao_modelo` | string | "v1.0.0" |
| `timestamp_processamento` | string | ISO 8601 |
| `hash_texto` | string | SHA256 do texto original |

### Referências

- [Source: _bmad-output/planning-artifacts/epics.md#Story-1.4]
- [Source: _bmad-output/planning-artifacts/architecture/architecture-bmad-2026-07-21/ARCHITECTURE-SPINE-Bruno.md#AD-3]
- [Source: _bmad-output/planning-artifacts/architecture/architecture-bmad-2026-07-21/ARCHITECTURE-SPINE-Bruno.md#AD-5]

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- `src/processamento.py` (NEW)
- `data/processed/` (NEW — diretório)
