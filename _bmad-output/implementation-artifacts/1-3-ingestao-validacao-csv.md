# Story 1.3: Ingestão e Validação de CSV

Status: ready-for-dev

## Story

As a analista,
I want um script `ingestao.py` que valide e normalize o CSV de entrada,
so that eu possa carregar manifestações com formato padronizado.

## Acceptance Criteria

1. **Given** um arquivo CSV com colunas id, texto e opcionalmente data, orgao, municipio, canal, tipologia_declarada
   **When** `python src/ingestao.py manifestacoes.csv` é executado
   **Then** o CSV é validado (colunas obrigatórias presentes, encoding UTF-8)
   **And** normalizado (datas convertidas para YYYY-MM-DD, strings trimadas)
   **And** salvo em `data/raw/manifestacoes_normalizado.csv`

2. **Given** um CSV com colunas obrigatórias faltando
   **When** a validação é executada
   **Then** uma mensagem de erro clara é exibida: "Colunas obrigatórias ausentes: [lista]"
   **And** o script retorna código 1

3. **Given** o script é executado sem argumentos
   **When** ocorre a execução
   **Then** exibe instruções de uso: "Uso: python src/ingestao.py <caminho_csv>"

## Tasks / Subtasks

- [ ] Criar arquivo `src/ingestao.py`
  - [ ] Implementar validação de colunas obrigatórias
  - [ ] Implementar normalização de datas (para YYYY-MM-DD)
  - [ ] Implementar trim de strings
  - [ ] Implementar salvamento em `data/raw/`
- [ ] Criar diretório `data/raw/` se não existir
- [ ] Testar script com CSV válido e inválido

## Dev Notes

### Dependências

- `pandas` — `import pandas as pd`
- `src/utils.py` — `from utils import carregar_csv`
- `os` — para criar diretórios
- `sys` — para argumentos de linha de comando

### Detalhes de Implementação

```python
import sys
import os
import pandas as pd
from utils import carregar_csv

def validar_csv(df):
    """Valida que colunas obrigatórias existem."""
    colunas_obrigatorias = ['id', 'texto']
    colunas_faltando = [c for c in colunas_obrigatorias if c not in df.columns]
    if colunas_faltando:
        raise ValueError(f"Colunas obrigatórias ausentes: {colunas_faltando}")
    return True

def normalizar_df(df):
    """Normaliza o DataFrame: datas, strings."""
    # Normalizar datas para YYYY-MM-DD
    if 'data' in df.columns:
        df['data'] = pd.to_datetime(df['data'], errors='coerce').dt.strftime('%Y-%m-%d')
    
    # Trim strings em colunas de texto
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].str.strip()
    
    return df

def main():
    if len(sys.argv) < 2:
        print("Uso: python src/ingestao.py <caminho_csv>")
        sys.exit(1)
    
    caminho_csv = sys.argv[1]
    
    try:
        df = carregar_csv(caminho_csv)
        df = normalizar_df(df)
        
        # Criar diretório se não existir
        os.makedirs('data/raw', exist_ok=True)
        
        # Salvar CSV normalizado
        df.to_csv('data/raw/manifestacoes_normalizado.csv', index=False, encoding='utf-8-sig')
        print(f"Ingestão concluída. {len(df)} manifestações salvas em data/raw/manifestacoes_normalizado.csv")
        
    except ValueError as e:
        print(f"Erro de validação: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print(f"Arquivo não encontrado: {caminho_csv}")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

### Estrutura de Diretórios

```
oge-insight/
├── src/
│   └── ingestao.py          # <-- Este arquivo
├── data/
│   └── raw/                  # <-- Saída do script (criar se não existir)
│       └── manifestacoes_normalizado.csv
```

### Referências

- [Source: _bmad-output/planning-artifacts/epics.md#Story-1.3]
- [Source: _bmad-output/planning-artifacts/architecture/architecture-bmad-2026-07-21/ARCHITECTURE-SPINE-Bruno.md#AD-2]
- [Source: _bmad-output/planning-artifacts/architecture/architecture-bmad-2026-07-21/ARCHITECTURE-SPINE-Bruno.md#AD-5]

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- `src/ingestao.py` (NEW)
- `data/raw/` (NEW — diretório)
