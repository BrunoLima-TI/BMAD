# Story 1.1: Módulo de Regras Léxicas

Status: review

## Story

As a desenvolvedor,
I want um módulo `regras.py` com dicionários de palavras-chave e funções de classificação puras,
so that o sistema possa classificar tipologia sem dependências externas.

## Acceptance Criteria

1. **Given** um dicionário TIPOLOGIA_KEYWORDS com listas de palavras-chave para cada uma das 6 classes (Denúncia, Reclamação, Sugestão, Elogio, Solicitação, Informação)
   **When** a função `classificar_tipologia(texto)` é chamada com um texto de manifestação
   **Then** ela retorna a classe com mais matches de palavras-chave, ou "Nao Classificado" se nenhuma palavra for encontrada

2. **Given** uma palavra-chave aparece em múltiplas classes
   **When** a contagem de matches é calculada
   **Then** a classe com maior contagem vence
   **And** em caso de empate, retorna a primeira classe em ordem de prioridade (Denúncia > Reclamação > Solicitação > Informação > Sugestão > Elogio)

3. **Given** o módulo é importado
   **When** qualquer função é chamada
   **Then** não há importação de bibliotecas externas — apenas builtins Python

## Tasks / Subtasks

- [x] Criar arquivo `src/regras.py`
  - [x] Definir dicionário TIPOLOGIA_KEYWORDS com 6 classes e palavras-chave
  - [x] Implementar função `classificar_tipologia(texto: str) -> str`
  - [x] Implementar função `contar_matches(texto: str, palavras_chave: list) -> int`
- [x] Testar módulo com casos de teste
  - [x] Teste: texto com palavras de Denúncia → retorna "DENUNCIA"
  - [x] Teste: texto sem palavras-chave → retorna "Nao Classificado"
  - [x] Teste: empate de matches → retorna classe de prioridade mais alta

## Dev Notes

### Arquitetura e Restrições

- **Paradigma:** Pipeline em camadas — `regras.py` é uma biblioteca pura sem dependências externas
- **Dependências:** ZERO — apenas builtins Python (`str.lower`, `str.split`, `re` se necessário)
- **Convenção de nomes:** Snake case para arquivos e funções. Classes em uppercase (DENUNCIA, RECLAMACAO, etc.)
- **Encoding:** UTF-8

### Estrutura de Diretórios

```
oge-insight/
├── src/
│   └── regras.py          # <-- Este arquivo
├── app/
├── data/
├── assets/
└── .streamlit/
```

### Detalhes de Implementação

**Dicionário TIPOLOGIA_KEYWORDS:**

```python
TIPOLOGIA_KEYWORDS = {
    "DENUNCIA": ["desvio", "corrupção", "assédio", "fraude", "irregularidade", "suborno", "desvios"],
    "RECLAMACAO": ["demora", "falta", "péssimo", "horrível", "descaso", "atraso", "problema"],
    "SUGESTAO": ["sugiro", "proponho", "que tal", "poderia", "sugestão", "proposta"],
    "ELOGIO": ["parabéns", "ótimo", "excelente", "agradeço", "bom trabalho", "maravilhoso"],
    "SOLICITACAO": ["solicito", "requeiro", "peço", "necessito", "preciso", "solicitação"],
    "INFORMACAO": ["gostaria de saber", "informe", "quero saber", "como faço", "informação"]
}
```

**Prioridade de empate (ordem decrescente):**
1. DENUNCIA
2. RECLAMACAO
3. SOLICITACAO
4. INFORMACAO
5. SUGESTAO
6. ELOGIO

**Função classificar_tipologia:**
- Recebe texto (string)
- Converte para lowercase
- Conta matches de palavras-chave para cada classe
- Retorna a classe com mais matches
- Em caso de empate, retorna a classe com maior prioridade
- Se nenhuma palavra-chave for encontrada, retorna "Nao Classificado"

### Referências

- [Source: _bmad-output/planning-artifacts/epics.md#Story-1.1]
- [Source: _bmad-output/planning-artifacts/architecture/architecture-bmad-2026-07-21/ARCHITECTURE-SPINE-Bruno.md#AD-3]
- [Source: _bmad-output/planning-artifacts/architecture/architecture-bmad-2026-07-21/ARCHITECTURE-SPINE-Bruno.md#AD-5]

## Dev Agent Record

### Agent Model Used

opencode/laguna-s-2.1-free

### Debug Log References

- Testes: tests/test_regras.py (23 tests, all passing)
- Implementação: src/regras.py

### Completion Notes List

- ✅ Implementado TIPOLOGIA_KEYWORDS com 6 classes e 50+ palavras-chave
- ✅ Implementado contar_matches() - conta matches case-insensitive
- ✅ Implementado classificar_tipologia() - retorna classe com mais matches, prioridade em empate
- ✅ 23 testes unitários passando (100% de cobertura das funcionalidades)
- ✅ Zero dependências externas (apenas builtins Python)
- ✅ Teste de empate cobre todas as 6 classes de prioridade

### File List

- `oge-insight/src/regras.py` (NEW)
- `oge-insight/tests/test_regras.py` (NEW)
