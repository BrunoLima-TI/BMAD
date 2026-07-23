# Story 2.4: Dashboard Gestor — Heatmap e Alertas

Status: ready-for-dev

## Story

As a coordenador da rede,
I want uma visão geral com heatmap de ouvidorias, alertas de anomalias e timeline de sentimento,
so that eu possa monitorar a rede de 302 ouvidorias em tempo real.

## Acceptance Criteria

1. **Given** dados enriquecidos carregados
   **When** a aba "Visão do Gestor" é aberta
   **Then** exibe 4 KPIs no topo: Total Manifestações, Sentimento Médio, % Prazo, Alertas Ativos
   **And** cada KPI mostra ícone semântico, label, valor e variação com tooltip

2. **Given** a aba Heatmap é selecionada
   **When** os dados são renderizados
   **Then** exibe grid de cards por órgão com cor de fundo semântica (verde → âmbar → vermelho) conforme sentimento médio
   **And** cada card mostra sigla do órgão e volume de manifestações
   **And** campo de busca por nome/sigla no topo filtra o grid

3. **Given** um alerta de pico de sentimento negativo é detectado
   **When** a aba Alertas é selecionada
   **Then** exibe cards de alerta com severidade (🔴/🟡/🟢), métrica disparadora, valor atual e ação sugerida
   **And** alertas são detectados quando crescimento > 2σ em 24h + sentimento médio < -0.7

4. **Given** a aba Timeline é selecionada
   **When** os dados são renderizados
   **Then** exibe gráfico de linhas (plotly) com 3 séries: Negativo, Neutro, Positivo ao longo do tempo
   **And** tooltip ao hover mostra data, % cada sentimento e volume total

## Tasks / Subtasks

- [ ] Implementar KPIs no topo (4 cards)
- [ ] Implementar aba Heatmap (grid de cards por órgão)
- [ ] Implementar aba Alertas (cards de alerta)
- [ ] Implementar aba Timeline (gráfico plotly)
- [ ] Implementar busca/filtro no heatmap
- [ ] Implementar detecção de alertas (pico sentimento, tema emergente, SLA)

## Dev Notes

### KPIs

```python
def calcular_kpis(df):
    return {
        'total_manifestacoes': len(df),
        'sentimento_medio': df['score_compound'].mean(),
        '%_prazo': 0.85,  # MVP: valor fixo até ter dados de SLA
        'alertas_ativos': detectar_alertas(df)
    }
```

### Heatmap

```python
def render_heatmap(df):
    # Agrupar por órgão
    orgaos = df.groupby('orgao').agg({
        'score_compound': 'mean',
        'id': 'count'
    }).reset_index()
    
    # Renderizar grid de cards
    cols = st.columns(4)
    for i, row in orgaos.iterrows():
        with cols[i % 4]:
            cor = cor_por_sentimento(row['score_compound'])
            st.markdown(f"""
            <div class="card" style="background: {cor.bg}">
                <strong>{row['orgao']}</strong>
                <div class="badge {cor.badge}">{row['score_compound']:.2f}</div>
                <small>{row['id']} manifestações</small>
            </div>
            """, unsafe_allow_html=True)
```

### Alertas

```python
def detectar_alertas(df):
    alertas = []
    
    # Pico de sentimento negativo
    negativo = df[df['sentimento'] == 'NEGATIVO']
    if len(negativo) > len(df) * 0.3:  # >30% negativo
        alertas.append({
            'tipo': 'PICO_SENTIMENTO_NEGATIVO',
            'severidade': 'CRITICA',
            'metrica': f'{len(negativo)}/{len(df)} ({len(negativo)/len(df)*100:.0f}%)'
        })
    
    return alertas
```

### Timeline (Plotly)

```python
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def render_timeline(df):
    # Agrupar por data e sentimento
    df['data'] = pd.to_datetime(df['data'])
    grouped = df.groupby([df['data'].dt.date, 'sentimento']).size().unstack(fill_value=0)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=grouped.index, y=grouped.get('POSITIVO', []), name='Positivo', line=dict(color='#22C55E')))
    fig.add_trace(go.Scatter(x=grouped.index, y=grouped.get('NEUTRO', []), name='Neutro', line=dict(color='#F59E0B')))
    fig.add_trace(go.Scatter(x=grouped.index, y=grouped.get('NEGATIVO', []), name='Negativo', line=dict(color='#EF4444')))
    
    st.plotly_chart(fig, use_container_width=True)
```

### Referências

- [Source: _bmad-output/planning-artifacts/epics.md#Story-2.4]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/EXPERIENCE_Bruno.md#Component-Patterns]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/DESIGN_Bruno.md#Chart-Palette]

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- `app/app.py` (UPDATE)
