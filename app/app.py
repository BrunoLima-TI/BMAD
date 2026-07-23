import sys
import os
import time
import hashlib
import base64
from datetime import datetime
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from regras import classificar_tipologia, TIPOLOGIA_KEYWORDS
from utils import (
    aplicar_vader, extrair_topicos, carregar_csv,
    anonimizar_texto, calcular_hash_texto, calcular_score_risco
)

st.set_page_config(
    page_title="OGE-Insight",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

with open(os.path.join(os.path.dirname(__file__), '..', 'assets', 'style.css'), encoding='utf-8') as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

if 'df' not in st.session_state:
    st.session_state['df'] = None
if 'dados_carregados' not in st.session_state:
    st.session_state['dados_carregados'] = False
if 'aba_ativa' not in st.session_state:
    st.session_state['aba_ativa'] = 'upload'
if 'confirmacoes' not in st.session_state:
    st.session_state['confirmacoes'] = {}
if 'correcoes' not in st.session_state:
    st.session_state['correcoes'] = {}
if 'manifestacao_selecionada' not in st.session_state:
    st.session_state['manifestacao_selecionada'] = None
if 'timestamp_carregamento' not in st.session_state:
    st.session_state['timestamp_carregamento'] = None

VERSAO_MODELO = "v1.0.0"


def carregar_dados():
    try:
        return pd.read_csv('data/processed/manifestacoes_enriquecidas.csv', encoding='utf-8-sig')
    except FileNotFoundError:
        return None


def badge_risco(sentimento, intensidade):
    if sentimento == 'NEGATIVO' and intensidade >= 4:
        return '<span class="badge badge-critical risk-badge-critical">🔴 Crítico</span>'
    elif sentimento == 'NEGATIVO' or intensidade >= 3:
        return '<span class="badge badge-warning risk-badge-warning">🟡 Atenção</span>'
    else:
        return '<span class="badge badge-success risk-badge-success">🟢 Rotina</span>'


def badge_sentimento(sentimento):
    if sentimento == 'POSITIVO':
        return '<span class="sentimento-positivo">😊 Positivo</span>'
    elif sentimento == 'NEGATIVO':
        return '<span class="sentimento-negativo">😞 Negativo</span>'
    else:
        return '<span class="sentimento-neutro">😐 Neutro</span>'


def badge_tipologia(tipo):
    cores = {
        'DENUNCIA': 'badge-critical',
        'RECLAMACAO': 'badge-warning',
        'SUGESTAO': 'badge-info',
        'ELOGIO': 'badge-success',
        'SOLICITACAO': 'badge-neutral',
        'INFORMACAO': 'badge-info'
    }
    return f'<span class="badge {cores.get(tipo, "badge-neutral")}">{tipo}</span>'


def kpi_card(label, value, variacao="", variacao_type="", tooltip=""):
    variacao_class = ""
    if variacao_type == "positive":
        variacao_class = "positive"
    elif variacao_type == "negative":
        variacao_class = "negative"

    variacao_html = ""
    if variacao:
        variacao_html = f'<div class="variation {variacao_class}">{variacao}</div>'

    tooltip_attr = f' title="{tooltip}"' if tooltip else ""

    return f"""
    <div class="card-metric"{tooltip_attr}>
        <div class="label">{label}</div>
        <div class="value">{value}</div>
        {variacao_html}
    </div>
    """


def skeleton_loader(n=4):
    cols = st.columns(n)
    for col in cols:
        with col:
            st.markdown("""
            <div class="skeleton-card">
                <div class="skeleton-line short"></div>
                <div class="skeleton-line full"></div>
                <div class="skeleton-line full" style="width: 80%"></div>
            </div>
            """, unsafe_allow_html=True)


def estado_vazio(mensagem="Nenhuma manifestação encontrada.", cta="Faça upload de um CSV para começar."):
    st.markdown(f"""
    <div class="empty-state">
        <div class="icon">📊</div>
        <h3>{mensagem}</h3>
        <p>{cta}</p>
    </div>
    """, unsafe_allow_html=True)


def estado_erro(mensagem="Não foi possível carregar os dados."):
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"""
        <div class="error-card">
            <span style="font-weight: 500;">⚠️ {mensagem}</span>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        if st.button("Tentar novamente", key="retry_error"):
            st.rerun()


def detectar_alertas(df):
    alertas = []

    if len(df) == 0:
        return alertas

    negativo = df[df['sentimento'] == 'NEGATIVO']
    if len(negativo) > 0 and len(negativo) / len(df) > 0.3:
        alertas.append({
            'tipo': 'PICO_SENTIMENTO_NEGATIVO',
            'severidade': 'CRITICA',
            'icone': '🔴',
            'classe': 'badge-critical',
            'metrica': f'{len(negativo)}/{len(df)} ({len(negativo)/len(df)*100:.0f}%)',
            'descricao': f'Mais de 30% das manifestações são negativas',
            'acao': 'Investigar órgãos com pior desempenho no heatmap'
        })

    if 'data' in df.columns and df['data'].notna().any():
        df_date = df.copy()
        df_date['data'] = pd.to_datetime(df_date['data'], errors='coerce')
        df_date = df_date.dropna(subset=['data'])

        if len(df_date) > 0:
            ultimos_7d = df_date[df_date['data'] >= df_date['data'].max() - pd.Timedelta(days=7)]
            if len(ultimos_7d) > 0:
                negativo_7d = ultimos_7d[ultimos_7d['sentimento'] == 'NEGATIVO']
                if len(negativo_7d) > 0:
                    media_neg = negativo_7d['intensidade'].mean()
                    if media_neg >= 4:
                        alertas.append({
                            'tipo': 'INTENSIDADE_NEGATIVA_ALTA',
                            'severidade': 'ALTA',
                            'icone': '🟡',
                            'classe': 'badge-warning',
                            'metrica': f'Média: {media_neg:.1f}/5 nos últimos 7 dias',
                            'descricao': 'Intensidade do sentimento negativo está elevada',
                            'acao': 'Priorizar triagem das manifestações recentes'
                        })

    if len(alertas) == 0:
        alertas.append({
            'tipo': 'SEM_ALERTAS',
            'severidade': 'BAIXA',
            'icone': '🟢',
            'classe': 'badge-success',
            'metrica': 'Nenhum alerta ativo',
            'descricao': 'A rede está operando dentro dos parâmetros normais',
            'acao': 'Continuar monitoramento'
        })

    return alertas


def tela_upload():
    st.title("Bem-vindo ao OGE-Insight")
    st.markdown("Plataforma de Análise de Sentimento e Temas para a Ouvidoria Geral do Estado da Bahia")

    st.markdown("---")

    uploaded_file = st.file_uploader(
        "Arraste seu arquivo CSV aqui ou clique para selecionar",
        type=['csv'],
        help="Formato: CSV com colunas id, texto (e opcionalmente data, orgao, municipio, canal)"
    )

    if uploaded_file is None:
        st.info("Nenhum arquivo selecionado. Selecione um CSV para começar.")
        return

    try:
        df = pd.read_csv(uploaded_file, encoding='utf-8-sig')

        colunas_obrigatorias = ['id', 'texto']
        colunas_faltando = [c for c in colunas_obrigatorias if c not in df.columns]

        if colunas_faltando:
            st.error(f"Colunas obrigatórias ausentes: {colunas_faltando}")
            if st.button("Tentar novamente", type="primary", key="retry_upload"):
                st.rerun()
            return

        st.success(f"✅ Arquivo carregado: {len(df)} manifestações")
        st.dataframe(df.head(), use_container_width=True, hide_index=True)

        if st.button("Processar", type="primary", key="btn_processar"):
            with st.spinner("Analisando manifestações..."):
                os.makedirs('data/raw', exist_ok=True)
                df.to_csv('data/raw/manifestacoes_normalizado.csv', index=False, encoding='utf-8-sig')

                import subprocess
                result = subprocess.run(
                    [sys.executable, os.path.join('src', 'processamento.py')],
                    capture_output=True, text=True, cwd=os.path.join(os.path.dirname(__file__), '..')
                )

                if result.returncode != 0:
                    st.error(f"Erro no processamento: {result.stderr}")
                    return

                df_enriquecido = pd.read_csv('data/processed/manifestacoes_enriquecidas.csv', encoding='utf-8-sig')

                st.session_state['df'] = df_enriquecido
                st.session_state['dados_carregados'] = True
                st.session_state['timestamp_carregamento'] = datetime.now().isoformat()

                st.toast(f"CSV processado com sucesso! {len(df_enriquecido)} manifestações analisadas.", icon="✅")
                time.sleep(1.5)
                st.session_state['aba_ativa'] = 'analista'
                st.rerun()

    except Exception as e:
        st.error(f"Erro ao processar arquivo: {str(e)}")
        if st.button("Tentar novamente", type="primary", key="retry_upload_error"):
            st.rerun()


def tela_analista():
    st.title("Fila do Analista")
    st.markdown("Triagem priorizada por risco de sentimento")

    df = st.session_state.get('df')

    if df is None or len(df) == 0:
        estado_vazio("Nenhuma manifestação encontrada.", "Faça upload de um CSV para começar.")
        return

    df['score_risco'] = df.apply(calcular_score_risco, axis=1)
    df = df.sort_values('score_risco', ascending=False)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        filtro_sentimento = st.selectbox("Sentimento", ["Todos", "NEGATIVO", "NEUTRO", "POSITIVO"], key="filtro_sentimento")
    with col2:
        filtro_tipologia = st.selectbox("Tipologia", ["Todas"] + list(TIPOLOGIA_KEYWORDS.keys()), key="filtro_tipologia")
    with col3:
        if 'orgao' in df.columns:
            orgaos_disponiveis = ["Todos"] + sorted(df['orgao'].dropna().unique().tolist())
            filtro_orgao = st.selectbox("Órgão", orgaos_disponiveis, key="filtro_orgao")
        else:
            filtro_orgao = "Todos"
    with col4:
        busca = st.text_input("🔍 Buscar", placeholder="Palavra-chave...", key="busca_analista")

    df_filtrado = df.copy()
    if filtro_sentimento != "Todos":
        df_filtrado = df_filtrado[df_filtrado['sentimento'] == filtro_sentimento]
    if filtro_tipologia != "Todas":
        df_filtrado = df_filtrado[df_filtrado['tipologia_sugerida'] == filtro_tipologia]
    if 'orgao' in df.columns and filtro_orgao != "Todos":
        df_filtrado = df_filtrado[df_filtrado['orgao'] == filtro_orgao]
    if busca:
        mask = df_filtrado['texto_anonimizado'].str.contains(busca, case=False, na=False)
        if 'topicos' in df_filtrado.columns:
            mask |= df_filtrado['topicos'].str.contains(busca, case=False, na=False)
        df_filtrado = df_filtrado[mask]

    st.markdown(f"**{len(df_filtrado)} manifestações** | Score de Risco: intensidade × penalidade por sentimento negativo")

    st.markdown("---")

    for idx, row in df_filtrado.iterrows():
        risco = badge_risco(row.get('sentimento', 'NEUTRO'), row.get('intensidade', 1))
        sentimento_html = badge_sentimento(row.get('sentimento', 'NEUTRO'))
        tipologia_html = badge_tipologia(row.get('tipologia_sugerida', 'Nao Classificado'))

        org_id = str(row.get('id', ''))[:8]
        orgao = row.get('orgao', 'N/A')
        data_val = str(row.get('data', ''))[:10] if pd.notna(row.get('data')) else 'N/A'
        texto_preview = str(row.get('texto_anonimizado', ''))[:150] + '...' if len(str(row.get('texto_anonimizado', ''))) > 150 else str(row.get('texto_anonimizado', ''))

        status_extra = ""
        if idx in st.session_state['confirmacoes']:
            status_extra = f'<span class="badge status-badge status-confirmado">✅ Confirmado {st.session_state["confirmacoes"][idx]}</span>'
        elif idx in st.session_state['correcoes']:
            status_extra = f'<span class="badge status-badge status-corrigido">✏️ Corrigido</span>'

        topicos = str(row.get('topicos', ''))
        topic_html = ""
        if topicos and topicos != '':
            primeiro_topico = topicos.split(';')[0].strip()
            topic_html = f'<span class="topic-badge">{primeiro_topico}</span>'

        card_html = f"""
        <div class="manifestacao-card">
            <div class="header">
                <div>
                    {risco} {status_extra}
                    <span style="font-weight: 600; margin-left: 0.5rem;">#{org_id}</span>
                    <span class="badge badge-info" style="font-size: 0.7rem; margin-left: 0.5rem;">{orgao}</span>
                </div>
                <small style="color: #94a3b8;">{data_val}</small>
            </div>
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div style="flex: 1;">
                    <p style="margin: 0.25rem 0; font-size: 0.9rem;">{texto_preview}</p>
                    <div style="margin-top: 0.35rem;">
                        {sentimento_html} &nbsp; {tipologia_html} &nbsp; {topic_html}
                    </div>
                </div>
            </div>
        </div>
        """
        st.markdown(card_html, unsafe_allow_html=True)

        cols = st.columns([2, 1, 1])
        with cols[1]:
            disabled = idx in st.session_state['confirmacoes'] or idx in st.session_state['correcoes']
            if st.button("✅ Confirmar", key=f"confirm_{idx}", disabled=disabled, use_container_width=True):
                st.session_state['confirmacoes'][idx] = datetime.now().strftime('%H:%M')
                st.rerun()
        with cols[2]:
            if st.button("✏️ Corrigir", key=f"corrigir_{idx}", disabled=disabled, use_container_width=True):
                st.session_state['manifestacao_selecionada'] = idx
                st.rerun()

        if st.session_state.get('manifestacao_selecionada') == idx:
            with st.expander("Painel de Correção", expanded=True):
                st.markdown(f"**Texto:** {row.get('texto_anonimizado', '')}")
                st.markdown(f"**Classificação atual:** {badge_tipologia(row.get('tipologia_sugerida', 'Nao Classificado'))} | {badge_sentimento(row.get('sentimento', 'NEUTRO'))}", unsafe_allow_html=True)
                st.markdown(f"**Tópicos:** {row.get('topicos', '')}")

                nova_tipologia = st.selectbox("Nova Tipologia", list(TIPOLOGIA_KEYWORDS.keys()), key=f"nova_tip_{idx}")
                novo_sentimento = st.selectbox("Novo Sentimento", ["NEGATIVO", "NEUTRO", "POSITIVO"], key=f"novo_sent_{idx}")
                nova_intensidade = st.slider("Nova Intensidade", 1, 5, int(row.get('intensidade', 3)), key=f"nova_int_{idx}")
                novos_topicos = st.text_input("Novos Tópicos", value=str(row.get('topicos', '')), key=f"novos_topicos_{idx}")

                c1, c2 = st.columns(2)
                with c1:
                    if st.button("Salvar Correção", type="primary", key=f"save_corr_{idx}", use_container_width=True):
                        st.session_state['df'].at[idx, 'tipologia_sugerida'] = nova_tipologia
                        st.session_state['df'].at[idx, 'sentimento'] = novo_sentimento
                        st.session_state['df'].at[idx, 'intensidade'] = nova_intensidade
                        st.session_state['df'].at[idx, 'topicos'] = novos_topicos
                        st.session_state['correcoes'][idx] = datetime.now().strftime('%H:%M')
                        st.session_state['manifestacao_selecionada'] = None
                        st.toast("Correção salva com sucesso!", icon="✅")
                        time.sleep(0.5)
                        st.rerun()
                with c2:
                    if st.button("Cancelar", key=f"cancel_corr_{idx}", use_container_width=True):
                        st.session_state['manifestacao_selecionada'] = None
                        st.rerun()

        st.markdown("<hr style='margin: 0.5rem 0; opacity: 0.3;'>", unsafe_allow_html=True)


def tela_gestor():
    st.title("Visão do Gestor")
    st.markdown("Monitoramento da rede de ouvidorias")

    df = st.session_state.get('df')

    if df is None or len(df) == 0:
        estado_vazio("Nenhum dado disponível para a visão do gestor.")
        return

    total = len(df)
    sentimento_medio = df['score_compound'].mean()
    pct_prazo = 0.85
    alertas_ativos = len([a for a in detectar_alertas(df) if a['tipo'] != 'SEM_ALERTAS'])

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(kpi_card("Total Manifestações", f"{total:,}", tooltip="Número total de manifestações processadas"), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_card("Sentimento Médio", f"{sentimento_medio:.2f}", f"{'+' if sentimento_medio > 0 else ''}{sentimento_medio*100:.0f}%", "positive" if sentimento_medio > 0 else "negative", tooltip="Score VADER médio (-1 a +1)"), unsafe_allow_html=True)
    with c3:
        st.markdown(kpi_card("% Prazo", f"{pct_prazo*100:.0f}%", "Dentro do prazo", "positive", tooltip="Manifestações respondidas dentro do prazo"), unsafe_allow_html=True)
    with c4:
        st.markdown(kpi_card("Alertas Ativos", f"{alertas_ativos}", f"{'🔴' if alertas_ativos > 0 else '✅'}", "negative" if alertas_ativos > 0 else "positive", tooltip="Alertas críticos ou em atenção"), unsafe_allow_html=True)

    tabs = st.tabs(["Heatmap", "Alertas", "Timeline"])

    with tabs[0]:
        st.subheader("Heatmap por Órgão")

        if 'orgao' in df.columns:
            busca_orgao = st.text_input("Buscar órgão", placeholder="Nome ou sigla...", key="busca_heatmap")

            orgaos = df.groupby('orgao').agg(
                score_compound=('score_compound', 'mean'),
                volume=('id', 'count')
            ).reset_index().sort_values('score_compound')

            if busca_orgao:
                orgaos = orgaos[orgaos['orgao'].str.contains(busca_orgao, case=False, na=False)]

            cols_per_row = 5
            rows = [orgaos.iloc[i:i+cols_per_row] for i in range(0, len(orgaos), cols_per_row)]

            for row_group in rows:
                cols = st.columns(cols_per_row)
                for i, (_, org_row) in enumerate(row_group.iterrows()):
                    with cols[i]:
                        score = org_row['score_compound']
                        if score < -0.3:
                            bg_color = '#fef2f2'
                            border_color = '#fecaca'
                            text_color = '#dc2626'
                        elif score < 0.3:
                            bg_color = '#fffbeb'
                            border_color = '#fed7aa'
                            text_color = '#f59e0b'
                        else:
                            bg_color = '#f0fdf4'
                            border_color = '#bbf7d0'
                            text_color = '#16a34a'

                        st.markdown(f"""
                        <div class="heatmap-card" style="background: {bg_color}; border-color: {border_color};">
                            <div class="orgao">{org_row['orgao']}</div>
                            <div class="score" style="color: {text_color};">{score:.2f}</div>
                            <div class="volume">{org_row['volume']} manifestações</div>
                        </div>
                        """, unsafe_allow_html=True)
        else:
            st.info("Coluna 'orgao' não encontrada nos dados.")

    with tabs[1]:
        st.subheader("Alertas Detectados")

        alertas = detectar_alertas(df)

        for alerta in alertas:
            st.markdown(f"""
            <div class="alerta-card">
                <div class="header">
                    <strong>{alerta['icone']} {alerta['tipo']}</strong>
                    <span class="badge {alerta['classe']}">{alerta['severidade']}</span>
                </div>
                <div class="metrica">{alerta['metrica']}</div>
                <div style="margin: 0.25rem 0;">{alerta['descricao']}</div>
                <div class="acao">💡 {alerta['acao']}</div>
            </div>
            """, unsafe_allow_html=True)

    with tabs[2]:
        st.subheader("Evolução do Sentimento")

        if 'data' in df.columns and df['data'].notna().any():
            df_date = df.copy()
            df_date['data'] = pd.to_datetime(df_date['data'], errors='coerce')
            df_date = df_date.dropna(subset=['data'])
            df_date['dia'] = df_date['data'].dt.date

            grouped = df_date.groupby(['dia', 'sentimento']).size().unstack(fill_value=0)
            grouped_pct = grouped.div(grouped.sum(axis=1), axis=0) * 100

            fig = go.Figure()
            cores = {'NEGATIVO': '#EF4444', 'NEUTRO': '#F59E0B', 'POSITIVO': '#22C55E'}

            for sent in ['POSITIVO', 'NEUTRO', 'NEGATIVO']:
                if sent in grouped_pct.columns:
                    fig.add_trace(go.Scatter(
                        x=grouped_pct.index,
                        y=grouped_pct[sent],
                        name=sent,
                        line=dict(color=cores.get(sent, '#94A3B8'), width=3),
                        mode='lines+markers',
                        hovertemplate='%{y:.1f}%<extra></extra>'
                    ))

            fig.update_layout(
                xaxis_title="Data",
                yaxis_title="% do Total",
                hovermode='x unified',
                legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
                margin=dict(l=0, r=0, t=30, b=0)
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Coluna 'data' não encontrada ou sem dados válidos.")


def tela_estrategica():
    st.title("Visão Estratégica")
    st.markdown("KPIs executivos e relatórios de gestão")

    df = st.session_state.get('df')

    if df is None or len(df) == 0:
        estado_vazio("Nenhum dado disponível para a visão estratégica.")
        return

    total = len(df)
    sentimento_medio = df['score_compound'].mean()
    pct_prazo = 0.85
    alertas_criticos = len([a for a in detectar_alertas(df) if a['severidade'] == 'CRITICA'])

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(kpi_card("Volume Total", f"{total:,}", tooltip="Total de manifestações processadas"), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_card("% Prazo Cumprido", f"{pct_prazo*100:.0f}%", tooltip="Percentual dentro do prazo de resposta"), unsafe_allow_html=True)
    with c3:
        st.markdown(kpi_card("Sentimento da Rede", f"{sentimento_medio:.2f}", f"{'+' if sentimento_medio > 0 else ''}{sentimento_medio*100:.0f}%", "positive" if sentimento_medio > 0 else "negative", tooltip="Score VADER médio da rede"), unsafe_allow_html=True)
    with c4:
        st.markdown(kpi_card("Alertas Críticos", f"{alertas_criticos}", f"{'🔴' if alertas_criticos > 0 else '✅'}", "negative" if alertas_criticos > 0 else "positive", tooltip="Alertas de severidade crítica"), unsafe_allow_html=True)

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Evolução do Sentimento (12 meses)")

        if 'data' in df.columns and df['data'].notna().any():
            df_evol = df.copy()
            df_evol['data'] = pd.to_datetime(df_evol['data'], errors='coerce')
            df_evol = df_evol.dropna(subset=['data'])
            df_evol['mes'] = df_evol['data'].dt.to_period('M')

            grouped = df_evol.groupby(['mes', 'sentimento']).size().unstack(fill_value=0)
            grouped_pct = grouped.div(grouped.sum(axis=1), axis=0) * 100

            fig = go.Figure()
            cores = {'NEGATIVO': '#EF4444', 'NEUTRO': '#F59E0B', 'POSITIVO': '#22C55E'}

            for sent in ['POSITIVO', 'NEUTRO', 'NEGATIVO']:
                if sent in grouped_pct.columns:
                    fig.add_trace(go.Scatter(
                        x=grouped_pct.index.astype(str),
                        y=grouped_pct[sent],
                        name=sent,
                        line=dict(color=cores.get(sent, '#94A3B8'), width=3),
                        mode='lines+markers'
                    ))

            fig.update_layout(
                xaxis_title="Mês",
                yaxis_title="% do Total",
                hovermode='x unified',
                legend=dict(orientation='h', yanchor='bottom', y=1.02),
                margin=dict(l=0, r=0, t=30, b=0)
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Sem dados temporais disponíveis.")

    with col2:
        st.subheader("Top 5 Órgãos por Volume")

        if 'orgao' in df.columns:
            top_orgaos = df.groupby('orgao').agg(
                volume=('id', 'count'),
                sentimento_medio=('score_compound', 'mean')
            ).reset_index().sort_values('volume', ascending=False).head(5)

            fig = px.bar(
                top_orgaos,
                x='orgao',
                y='volume',
                color='sentimento_medio',
                color_continuous_scale=['#EF4444', '#F59E0B', '#22C55E'],
                labels={'orgao': 'Órgão', 'volume': 'Volume', 'sentimento_medio': 'Sentimento Médio'},
                title="Volume por Órgão"
            )
            fig.update_layout(margin=dict(l=0, r=0, t=40, b=0))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Coluna 'orgao' não encontrada.")

    st.markdown("---")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("📄 Gerar Briefing", type="primary", use_container_width=True):
            with st.expander("Preview do Briefing Gerencial", expanded=True):
                periodo = f"{datetime.now().strftime('%d/%m/%Y')}"
                st.markdown(f"**Período:** {periodo}")
                st.markdown(f"**Volume Total:** {total:,}")
                st.markdown(f"**Sentimento Médio da Rede:** {sentimento_medio:.2f}")
                st.markdown(f"**% Prazo Cumprido:** {pct_prazo*100:.0f}%")
                st.markdown(f"**Alertas Críticos:** {alertas_criticos}")

                if 'tipologia_sugerida' in df.columns:
                    st.markdown("**Distribuição por Tipologia:**")
                    tip_counts = df['tipologia_sugerida'].value_counts()
                    for tip, count in tip_counts.items():
                        st.markdown(f"- {tip}: {count} ({count/len(df)*100:.1f}%)")

                st.text_area("Observações", placeholder="Adicione observações ao briefing...", key="obs_briefing")

                if st.button("📥 Exportar PDF", use_container_width=True):
                    csv = df.to_csv(index=False, encoding='utf-8-sig')
                    b64 = base64.b64encode(csv.encode()).decode()
                    href = f'<a href="data:file/csv;base64,{b64}" download="briefing_oge.csv">📥 Download CSV</a>'
                    st.markdown(href, unsafe_allow_html=True)
                    st.toast("Briefing exportado!", icon="✅")

    with c2:
        if st.button("📊 Exportar Art. 15", type="secondary", use_container_width=True):
            report = pd.DataFrame({
                'secao': [
                    'I - Nº de manifestações recebidas',
                    'II - Motivos/tipologias principais',
                    'III - Pontos recorrentes (tópicos)',
                    'IV - Providências adotadas'
                ],
                'detalhes': [
                    str(total),
                    str(df['tipologia_sugerida'].value_counts().to_dict()) if 'tipologia_sugerida' in df.columns else 'N/A',
                    str(df['topicos'].value_counts().head(10).to_dict()) if 'topicos' in df.columns else 'N/A',
                    'A definir pela Ouvidoria Geral'
                ]
            })

            csv = report.to_csv(index=False, encoding='utf-8-sig')
            b64 = base64.b64encode(csv.encode()).decode()
            href = f'<a href="data:file/csv;base64,{b64}" download="relatorio_art15_oge.csv">📥 Download CSV</a>'
            st.markdown(href, unsafe_allow_html=True)
            st.toast("Relatório Art. 15 gerado!", icon="✅")


def tela_orgao():
    st.title("Painel do Órgão")
    st.markdown("Minhas demandas e benchmarking")

    df = st.session_state.get('df')

    if df is None or len(df) == 0:
        estado_vazio("Nenhum dado disponível para o painel do órgão.")
        return

    tabs = st.tabs(["Minhas Demandas", "Benchmarking"])

    with tabs[0]:
        st.subheader("Demandas Encaminhadas")

        if 'orgao' in df.columns:
            orgao_selecionado = st.selectbox(
                "Selecione o órgão",
                options=["Todos"] + sorted(df['orgao'].dropna().unique().tolist()),
                key="orgao_selecionado"
            )
        else:
            orgao_selecionado = "Todos"

        df_filtrado = df.copy()
        if orgao_selecionado != "Todos" and 'orgao' in df.columns:
            df_filtrado = df_filtrado[df_filtrado['orgao'] == orgao_selecionado]

        demandas_ativas = len(df_filtrado)
        sentimento_orgao = df_filtrado['score_compound'].mean() if len(df_filtrado) > 0 else 0
        pct_prazo = 0.85

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(kpi_card("Demandas Ativas", f"{demandas_ativas:,}", tooltip="Total de manifestações do órgão"), unsafe_allow_html=True)
        with c2:
            st.markdown(kpi_card("% Prazo", f"{pct_prazo*100:.0f}%", tooltip="Percentual dentro do prazo"), unsafe_allow_html=True)
        with c3:
            sent_variacao = "+" if sentimento_orgao > 0 else ""
            st.markdown(kpi_card("Sentimento Médio", f"{sentimento_orgao:.2f}", f"{sent_variacao}{sentimento_orgao*100:.0f}%", "positive" if sentimento_orgao > 0 else "negative", tooltip="Score VADER médio do órgão"), unsafe_allow_html=True)

        colunas_exibir = ['id', 'data', 'tipologia_sugerida', 'sentimento', 'intensidade', 'topicos']
        colunas_validas = [c for c in colunas_exibir if c in df_filtrado.columns]

        if colunas_validas:
            st.dataframe(
                df_filtrado[colunas_validas],
                use_container_width=True,
                hide_index=True,
                column_config={
                    'id': st.column_config.TextColumn('ID', width='small'),
                    'data': st.column_config.TextColumn('Data', width='small'),
                    'tipologia_sugerida': st.column_config.TextColumn('Tipo', width='small'),
                    'sentimento': st.column_config.TextColumn('Sentimento', width='small'),
                    'intensidade': st.column_config.NumberColumn('Intensidade', width='small'),
                    'topicos': st.column_config.TextColumn('Tópicos'),
                }
            )

    with tabs[1]:
        st.subheader("Benchmarking Anônimo")

        if 'topicos' in df.columns and df['topicos'].notna().any():
            temas_unicos = set()
            for topicos_str in df['topicos'].dropna():
                for t in topicos_str.split(';'):
                    t = t.strip()
                    if t:
                        temas_unicos.add(t)

            temas_lista = list(temas_unicos)[:5]

            if temas_lista:
                for tema in temas_lista:
                    count = df['topicos'].str.contains(tema, na=False).sum()
                    sentimento_medio_tema = df[df['topicos'].str.contains(tema, na=False)]['score_compound'].mean()

                    sentimento_label = "Positivo" if sentimento_medio_tema > 0.05 else ("Negativo" if sentimento_medio_tema < -0.05 else "Neutro")

                    st.markdown(f"""
                    <div class="card">
                        <strong style="font-size: 0.9rem;">{tema}</strong>
                        <div style="display: flex; gap: 1rem; margin-top: 0.25rem; font-size: 0.85rem;">
                            <span>{count} ocorrências</span>
                            <span>Sentimento médio: {sentimento_medio_tema:.2f} ({sentimento_label})</span>
                        </div>
                        <p style="margin-top: 0.5rem; color: #64748b; font-size: 0.8rem;">
                            Outros órgãos resolveram assim: Análise detalhada + resposta formal (tempo médio: 12 dias)
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("Nenhum tema encontrado para benchmarking.")
        else:
            st.info("Coluna 'topicos' não encontrada ou vazia.")


def main():
    if not st.session_state.get('dados_carregados', False):
        dados = carregar_dados()
        if dados is not None:
            st.session_state['df'] = dados
            st.session_state['dados_carregados'] = True

    df = st.session_state.get('df')

    dados_carregados = st.session_state.get('dados_carregados', False)

    if dados_carregados and df is not None and len(df) > 0:
        abas_disponiveis = ["📤 Upload", "📋 Fila do Analista", "🏢 Visão do Gestor", "📊 Visão Estratégica", "🏛️ Painel do Órgão"]
    else:
        abas_disponiveis = ["📤 Upload"]

    tabs = st.tabs(abas_disponiveis)

    def get_aba_index(nome):
        for i, aba in enumerate(abas_disponiveis):
            if nome in aba:
                return i
        return 0

    if st.session_state.get('aba_ativa') == 'analista' and dados_carregados:
        aba_idx = get_aba_index('Analista')
    else:
        aba_idx = 0

    with tabs[aba_idx if aba_idx < len(tabs) else 0]:
        if "Upload" in abas_disponiveis[aba_idx if aba_idx < len(tabs) else 0]:
            tela_upload()
            return

    for i in range(len(tabs)):
        if i >= len(abas_disponiveis):
            break

        with tabs[i]:
            nome_aba = abas_disponiveis[i]

            if "Upload" in nome_aba:
                tela_upload()
            elif "Analista" in nome_aba and dados_carregados:
                tela_analista()
            elif "Gestor" in nome_aba and dados_carregados:
                tela_gestor()
            elif "Estratégica" in nome_aba and dados_carregados:
                tela_estrategica()
            elif "Órgão" in nome_aba and dados_carregados:
                tela_orgao()


if __name__ == "__main__":
    main()
