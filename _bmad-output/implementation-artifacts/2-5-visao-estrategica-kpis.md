# Story 2.5: Visão Estratégica — KPIs e Exportador

Status: ready-for-dev

## Story

As a ouvidora geral,
I want uma visão executiva com KPIs estratégicos e gerador de briefing,
so that eu possa tomar decisões e prestar contas rapidamente.

## Acceptance Criteria

1. **Given** dados carregados
   **When** a aba "Visão Estratégica" é aberta
   **Then** exibe 4 KPIs: Volume Total, % Prazo Cumprido, Sentimento Médio da Rede, Alertas Críticos
   **And** exibe gráfico "Evolução do Sentimento" (12 meses, 3 séries)
   **And** exibe tabela "Top 5 Órgãos por Volume" com sentimento médio

2. **Given** o usuário clica em "Gerar Briefing"
   **When** o modal abre
   **Then** exibe preview do briefing com período, KPIs e observações editáveis
   **And** botão [Exportar PDF] gera download do relatório

3. **Given** o usuário clica em "Exportar Art. 15"
   **When** a exportação é solicitada
   **Then** gera CSV com estrutura do Relatório Anual de Gestão (volume, motivos, pontos recorrentes, providências)
   **And** disponibiliza para download

## Tasks / Subtasks

- [ ] Implementar aba "Visão Estratégica" com 4 KPIs
- [ ] Implementar gráfico de evolução do sentimento (plotly)
- [ ] Implementar tabela Top 5 Órgãos
- [ ] Implementar botão "Gerar Briefing" com modal
- [ ] Implementar botão "Exportar Art. 15" (CSV)
- [ ] Implementar seção "Alertas Críticos"

## Dev Notes

### KPIs Estratégicos

```python
def kpis_estrategicos(df):
    return {
        'volume_total': len(df),
        '%_prazo': 0.85,  # MVP: fixo
        'sentimento_medio': df['score_compound'].mean(),
        'alertas_criticos': len(detectar_alertas(df))
    }
```

### Gráfico de Evolução

```python
def render_evolucao(df):
    df['data'] = pd.to_datetime(df['data'])
    df['mes'] = df['data'].dt.to_period('M')
    
    grouped = df.groupby(['mes', 'sentimento']).size().unstack(fill_value=0)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=grouped.index.astype(str), y=grouped.get('POSITIVO', []), 
                             name='Positivo', line=dict(color='#22C55E', width=3)))
    fig.add_trace(go.Scatter(x=grouped.index.astype(str), y=grouped.get('NEUTRO', []), 
                             name='Neutro', line=dict(color='#F59E0B', width=3)))
    fig.add_trace(go.Scatter(x=grouped.index.astype(str), y=grouped.get('NEGATIVO', []), 
                             name='Negativo', line=dict(color='#EF4444', width=3)))
    
    fig.update_layout(
        title="Evolução do Sentimento (12 meses)",
        xaxis_title="Mês",
        yaxis_title="% do Total",
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)
```

### Exportar Art. 15

```python
def exportar_art15(df):
    # Estrutura do Relatório Anual de Gestão
    report = {
        'secao': [
            'I - Nº de manifestações recebidas',
            'II - Motivos/tipologias',
            'III - Pontos recorrentes',
            'IV - Providências adotadas'
        ],
        'volume': [
            len(df),
            df['tipologia_sugerida'].value_counts().to_dict(),
            df['topicos'].value_counts().head(10).to_dict(),
            'A definir'
        ]
    }
    
    report_df = pd.DataFrame(report)
    csv = report_df.to_csv(index=False, encoding='utf-8-sig')
    
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="relatorio_art15.csv">📥 Download CSV</a>'
    st.markdown(href, unsafe_allow_html=True)
```

### Referências

- [Source: _bmad-output/planning-artifacts/epics.md#Story-2.5]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/EXPERIENCE_Bruno.md#Key-Flows]
- [Source: _bmad-output/planning-artifacts/prds/prd-bmad-2026-07-15/prd.md#FR-17]

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- `app/app.py` (UPDATE)
