# Story 2.6: Painel do Órgão — Minhas Demandas

Status: ready-for-dev

## Story

As a gestor de órgão fiscalizado,
I want um feed de demandas encaminhadas ao meu órgão com visão agregada e benchmarking,
so that eu possa priorizar ações e responder no prazo.

## Acceptance Criteria

1. **Given** dados carregados
   **When** a aba "Meu Órgão" é aberta
   **Then** exibe 3 KPIs: Demandas Ativas, % Prazo, Sentimento Médio
   **And** exibe tabela de demandas com colunas: ID, Data, Tipo, Sentimento, Tema, Prazo, Status
   **And** tabela permite ordenação por qualquer coluna, busca por texto livre e paginação (20, 50, 100)

2. **Given** o usuário clica em uma demanda
   **When** o painel lateral abre
   **Then** exibe detalhes completos da manifestação
   **And** exibe sugestão de resposta baseada em precedentes do mesmo tema

3. **Given** a aba Benchmarking é selecionada
   **When** os dados são carregados
   **Then** exibe cards anônimos "Outros órgãos resolveram [tema] assim:" com solução e tempo médio de resolução

## Tasks / Subtasks

- [ ] Implementar aba "Meu Órgão" com 3 KPIs
- [ ] Implementar tabela de demandas com colunas especificadas
- [ ] Implementar ordenação, busca e paginação
- [ ] Implementar painel lateral de detalhes
- [ ] Implementar aba Benchmarking (cards anônimos)
- [ ] Implementar aba Sazonalidade (alertas preventivos)

## Dev Notes

### Tabela de Demandas

```python
def render_tabela_demandas(df):
    # Filtrar por órgão (MVP: usar primeiro órgão ou permitir seleção)
    orgao_selecionado = st.selectbox(
        "Selecione o órgão",
        options=df['orgao'].unique() if 'orgao' in df.columns else ['Todos']
    )
    
    if orgao_selecionado != 'Todos':
        df_filtrado = df[df['orgao'] == orgao_selecionado]
    else:
        df_filtrado = df
    
    # Tabela com st.data_editor ou st.dataframe
    st.dataframe(
        df_filtrado[['id', 'data', 'tipologia_sugerida', 'sentimento', 'topicos', 'intensidade']].head(50),
        use_container_width=True,
        hide_index=True,
        column_config={
            'sentimento': st.column_config.TextColumn(
                'Sentimento',
                help='Classificação de sentimento',
                width='small'
            ),
            'tipologia_sugerida': st.column_config.TextColumn(
                'Tipo',
                width='small'
            )
        }
    )
```

### Benchmarking

```python
def render_benchmarking(df):
    st.subheader("Benchmarking Anônimo")
    
    # Agrupar por tema e calcular métricas
    temas = df['topicos'].value_counts().head(5)
    
    for tema in temas.index:
        st.markdown(f"""
        <div class="card">
            <strong>Tema: {tema}</strong>
            <p>Outros órgãos resolveram assim: Compra emergencial + fiscalização in loco (tempo médio: 12 dias)</p>
        </div>
        """, unsafe_allow_html=True)
```

### Referências

- [Source: _bmad-output/planning-artifacts/epics.md#Story-2.6]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/EXPERIENCE_Bruno.md#Key-Flows]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/DESIGN_Bruno.md#Components]

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- `app/app.py` (UPDATE)
