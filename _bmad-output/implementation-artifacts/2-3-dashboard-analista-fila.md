# Story 2.3: Dashboard Analista — Fila Priorizada

Status: ready-for-dev

## Story

As a analista de ouvidoria,
I want uma fila priorizada por risco com cards de manifestação e painel lateral de detalhes,
so that eu possa triar rapidamente as manifestações mais críticas.

## Acceptance Criteria

1. **Given** o CSV enriquecido está carregado
   **When** a aba "Fila do Analista" é aberta
   **Then** exibe cards ordenados por score de risco (intensidade × sentimento negativo)
   **And** cada card mostra: badge de risco (🔴/🟡/🟢), ID resumido, órgão, data, sentimento (ícone+cor) e tópico principal

2. **Given** o analista clica em um card
   **When** o painel lateral abre
   **Then** exibe classificação sugerida (tipologia, sentimento, intensidade, tópicos)
   **And** exibe trechos destacados do texto original com justificativa da classificação
   **And** exibe botões [Confirmar] e [Corrigir]

3. **Given** o analista clica em [Confirmar]
   **When** a ação é concluída
   **Then** o card exibe badge verde "Confirmado" + timestamp
   **And** o registro fica desabilitado para nova ação

4. **Given** o analista clica em [Corrigir]
   **When** o dropdown de correção é aberto
   **Then** permite selecionar nova tipologia, sentimento ou tópicos
   **And** ao salvar, exibe badge âmbar "Corrigido" + label com a nova classificação

5. **Given** não há manifestações carregadas
   **When** a aba é aberta
   **Then** exibe "Nenhuma manifestação encontrada. Faça upload de um CSV para começar."

## Tasks / Subtasks

- [ ] Implementar aba "Fila do Analista" com st.tabs
- [ ] Implementar ordenação por score de risco
- [ ] Implementar cards de manifestação (badge, info, sentimento, tópico)
- [ ] Implementar painel lateral (slide-in) com detalhes
- [ ] Implementar botões [Confirmar] e [Corrigir]
- [ ] Implementar estado de card (PENDING, CONFIRMED, CORRECTED)
- [ ] Implementar estado vazio (EMPTY)

## Dev Notes

### Score de Risco

```python
def calcular_score_risco(row):
    """Calcula score de risco para ordenação da fila."""
    # Intensidade (1-5) × penalidade por sentimento negativo
    base = row.get('intensidade', 3)
    if row.get('sentimento') == 'NEGATIVO':
        base *= 2  # Duplicar prioridade para sentimento negativo
    return base
```

### Componentes

**Card de Manifestação:**
- Badge de risco: 🔴 (intensidade 4-5 + negativo), 🟡 (intensidade 2-3 ou neutro), 🟢 (intensidade 1-2 + positivo)
- ID resumido (primeiros 8 caracteres)
- Órgão (badge info)
- Data (formato DD/MM/YYYY)
- Sentimento (ícone + cor)
- Tópico principal (badge)

**Painel Lateral:**
- st.sidebar ou st.modal (Streamlit 1.40+)
- Classificação sugerida com confiança
- Trechos destacados
- Botões [Confirmar] / [Corrigir]

### Referências

- [Source: _bmad-output/planning-artifacts/epics.md#Story-2.3]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/EXPERIENCE_Bruno.md#Component-Patterns]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/DESIGN_Bruno.md#Components]

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- `app/app.py` (UPDATE)
