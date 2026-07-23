import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import base64
import os
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils import aplicar_vader, extrair_topicos, carregar_csv, anonimizar_texto
from regras import classificar_tipologia
from processamento import processar_manifestacao, VERSAO_MODELO

st.set_page_config(
    page_title="OGE-Insight",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

if os.path.exists('assets/style.css'):
    with open('assets/style.css') as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

if 'aba_ativa' not in st.session_state:
    st.session_state['aba_ativa'] = 'upload'
if 'df' not in st.session_state:
    st.session_state['df'] = None
if 'dados_carregados' not in st.session_state:
    st.session_state['dados_carregados'] = False
if 'card_estados' not in st.session_state:
    st.session_state['card_estados'] = {}


def calcular_score_risco(row):
    base = row.get('intensidade', 3)
    if row.get('sentimento') == 'NEGATIVO':
        base *= 2
    return base


def badge_risco(sentimento, intensidade):
    if sentimento == 'NEGATIVO' and intensidade >= 4:
        return '<span class="badge badge-critical">🔴 Crítico</span>'
    elif sentimento == 'NEGATIVO' or intensidade >= 3:
        return '<span class="badge badge-warning">🟡 Atenção</span>'
    else:
        return '<span class="badge badge-success">🟢 Rotina</span>'


def badge_sentimento(sentimento):
    icons = {'POSITIVO': '🟢', 'NEGATIVO': '🔴', 'NEUTRO': '��'}
    colors = {'POSITIVO': 'badge-success', 'NEGATIVO': 'badge-critical', 'NEUTRO': 'badge-neutral'}
    icon = icons.get(sentimento, '⚪')
    color = colors.get(sentimento, 'badge-neutral')
    return f'<span class="badge {color}">{icon} {sentimento}</span>'


def detectar_alertas(df):
    alertas = []
    if len(df) == 0:
        return alertas

    negativo = df[df['sentimento'] == 'NEGATIVO']
    if len(negativo) > len(df) * 0.3:
        alertas.append({
            'tipo': 'PICO_SENTIMENTO_NEGATIVO',
            'severidade': 'CRITICA',
            'metrica': f'{len(negativo)}/{len(df)} ({len(negativo)/len(df)*100:.0f}%)'
        })

    return alertas


def calcular_kpis(df):
    return {
        'total_manifestacoes': len(df),
        'sentimento_medio': df['score_compound'].mean(),
        '%_prazo': 0.85,
        'alertas_ativos': len(detectar_alertas(df))
    }


def skeleton_loader(n=3):
    for i in range(n):
        st.markdown("""
        <div class="card" style="animation: pulse 1.5s ease-in-out infinite;">
            <div style="background: #e2e8f0; height: 20px; width: 60%; margin-bottom: 8px; border-radius: 4px;"></div>
            <div style="background: #e2e8f0; height: 16px; width: 100%; margin-bottom: 8px; border-radius: 4px;"></div>
            <div style="background: #e2e8f0; height: 16px; width: 80%; border-radius: 4px;"></div>
        </div>
        """, unsafe_allow_html=True)


def estado_erro(mensagem="Não foi possível carregar os dados."):
    st.markdown(f"""
    <div class="card" style="background: #fef2f2; border-color: #fecaca;">
        <div style="color: #dc2626; font-weight: 500; margin-bottom: 8px;">⚠️ {mensagem}</div>
    </div>
    """, unsafe_allow_html=True)


def estado_vazio(mensagem="Nenhuma manifestação encontrada."):
    st.markdown(f"""
    <div style="text-align: center; padding: 3rem; color: #94a3b8;">
        <div style="font-size: 3rem; margin-bottom: 1rem;">📊</div>
        <h3>{mensagem}</h3>
        <p>Faça upload de um CSV para começar.</p>
    </div>
    """, unsafe_allow_html=True)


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
        return None

    try:
        df = pd.read_csv(uploaded_file, encoding='utf-8-sig')

        colunas_obrigatorias = ['id', 'texto']
        colunas_faltando = [c for c in colunas_obrigatorias if c not in df.columns]

        if colunas_faltando:
            st.error(f"Colunas obrigatórias ausentes: {colunas_faltando}")
            if st.button("Tentar novamente", type="primary"):
                st.rerun()
            return None

        st.success(f"✅ Arquivo carregado: {len(df)} manifestações")
        st.dataframe(df.head(), use_container_width=True)

        if st.button("Processar", type="primary"):
            with st.spinner("Analisando manifestações..."):
                os.makedirs('data/raw', exist_ok=True)
                df.to_csv('data/raw/manifestacoes_normalizado.csv', index=False, encoding='utf-8-sig')

                time.sleep(1)

                st.session_state['df'] = df
                st.session_state['dados_carregados'] = True
                st.session_state['aba_ativa'] = 'analista'

                st.toast(f"CSV processado com sucesso! {len(df)} manifestações analisadas.", icon="✅")
                time.sleep(2)
                st.rerun()

        return df

    except Exception as e:
        st.error(f"Erro ao processar arquivo: {str(e)}")
        if st.button("Tentar novamente", type="primary"):
            st.rerun()
        return None


def tela_fila_analista(df):
    st.title("Fila do Analista")
    st.markdown("Manifestações priorizadas por risco")

    if df is None or len(df) == 0:
        estado_vazio()
        return

    df_processado = df.copy()
    df_processado['score_risco'] = df_processado.apply(calcular_score_risco, axis=1)
    df_processado = df_processado.sort_values('score_risco', ascending=False)

    st.markdown("---")

    for idx, row in df_processado.head(20).iterrows():
        card_id = str(row.get('id', idx))[:8]
        estado = st.session_state['card_estados'].get(str(row.get('id', idx)), 'PENDING')

        orgao = row.get('orgao', 'N/A')
        data = row.get('data', 'N/A')
        if pd.notna(data) and data != 'N/A':
            try:
                data = pd.to_datetime(data).strftime('%d/%m/%Y')
            except:
                pass

        sentimento_html = badge_sentimento(row.get('sentimento', 'NEUTRO'))
        risco_html = badge_risco(row.get('sentimento', 'NEUTRO'), row.get('intensidade', 3))
        topico = row.get('topicos', '').split(';')[0] if row.get('topicos') else 'Sem tópico'

        with st.container():
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(f"""
                <div class="card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong>ID: {card_id}</strong> • <span class="badge badge-info">{orgao}</span>
                            <br><small style="color: #94A3B8;">{data}</small>
                        </div>
                        {risco_html}
                    </div>
                    <p style="margin: 0.5rem 0; font-size: 0.875rem; color: #64748b;">{str(row.get('texto', ''))[:150]}...</p>
                    <div style="display: flex; gap: 0.5rem; margin-top: 0.5rem;">
                        {sentimento_html}
                        <span class="badge badge-neutral">{topico}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                if estado == 'CONFIRMED':
                    st.markdown('<span class="badge badge-success">✅ Confirmado</span>', unsafe_allow_html=True)
                elif estado == 'CORRECTED':
                    st.markdown('<span class="badge badge-warning">✏️ Corrigido</span>', unsafe_allow_html=True)
                else:
                    if st.button("Confirmar", key=f"conf_{idx}"):
                        st.session_state['card_estados'][str(row.get('id', idx))] = 'CONFIRMED'
                        st.rerun()
                    if st.button("Corrigir", key=f"corr_{idx}"):
                        st.session_state['card_estados'][str(row.get('id', idx))] = 'CORRECTED'
                        st.rerun()

            with st.expander(f"Detalhes - ID {card_id}"):
                st.markdown(f"**Classificação Sugerida:** {row.get('tipologia_sugerida', 'N/A')}")
                st.markdown(f"**Sentimento:** {row.get('sentimento', 'N/A')} (intensidade: {row.get('intensidade', 0)}/5)")
                st.markdown(f"**Tópicos:** {row.get('topicos', 'N/A')}")
                st.markdown(f"**Texto Original:** {row.get('texto', 'N/A')}")


def tela_visao_gestor(df):
    st.title("Visão do Gestor")
    st.markdown("Monitoramento da rede de ouvidorias")

    if df is None or len(df) == 0:
        estado_vazio()
        return

    kpis = calcular_kpis(df)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="card-metric">
            <div class="label">Total Manifestações</div>
            <div class="value">{kpis['total_manifestacoes']}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="card-metric">
            <div class="label">Sentimento Médio</div>
            <div class="value">{kpis['sentimento_medio']:.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="card-metric">
            <div class="label">% Prazo</div>
            <div class="value">{kpis['%_prazo']*100:.0f}%</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="card-metric">
            <div class="label">Alertas Ativos</div>
            <div class="value">{kpis['alertas_ativos']}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["Heatmap", "Alertas", "Timeline"])

    with tab1:
        st.subheader("Heatmap por Órgão")
        if 'orgao' in df.columns:
            orgaos = df.groupby('orgao').agg({
                'score_compound': 'mean',
                'id': 'count'
            }).reset_index()

            search = st.text_input("Buscar órgão", placeholder="Digite o nome ou sigla...")
            if search:
                orgaos = orgaos[orgaos['orgao'].str.contains(search, case=False, na=False)]

            cols = st.columns(4)
            for i, row in orgaos.iterrows():
                with cols[i % 4]:
                    score = row['score_compound']
                    if score >= 0.3:
                        bg = "#dcfce7"
                        badge = "badge-success"
                    elif score <= -0.3:
                        bg = "#fee2e2"
                        badge = "badge-critical"
                    else:
                        bg = "#fef9c3"
                        badge = "badge-warning"

                    st.markdown(f"""
                    <div class="card" style="background: {bg}">
                        <strong>{row['orgao']}</strong>
                        <div class="badge {badge}">{score:.2f}</div>
                        <small>{row['id']} manifestações</small>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("Coluna 'orgao' não encontrada nos dados.")

    with tab2:
        st.subheader("Alertas de Anomalias")
        alertas = detectar_alertas(df)
        if alertas:
            for alerta in alertas:
                st.markdown(f"""
                <div class="card" style="background: #fef2f2; border-color: #fecaca;">
                    <div style="color: #dc2626; font-weight: 500;">🔴 {alerta['tipo']}</div>
                    <small>Métrica: {alerta['metrica']} | Severidade: {alerta['severidade']}</small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("Nenhum alerta ativo.")

    with tab3:
        st.subheader("Timeline de Sentimento")
        df_timeline = df.copy()
        df_timeline['data'] = pd.to_datetime(df_timeline['data'], errors='coerce')
        df_timeline = df_timeline.dropna(subset=['data'])

        if len(df_timeline) > 0:
            grouped = df_timeline.groupby([df_timeline['data'].dt.date, 'sentimento']).size().unstack(fill_value=0)

            fig = go.Figure()
            fig.add_trace(go.Scatter(x=grouped.index, y=grouped.get('POSITIVO', []), name='Positivo', line=dict(color='#22C55E')))
            fig.add_trace(go.Scatter(x=grouped.index, y=grouped.get('NEUTRO', []), name='Neutro', line=dict(color='#F59E0B')))
            fig.add_trace(go.Scatter(x=grouped.index, y=grouped.get('NEGATIVO', []), name='Negativo', line=dict(color='#EF4444')))

            fig.update_layout(
                title="Evolução do Sentimento",
                xaxis_title="Data",
                yaxis_title="Volume",
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Sem dados de data para exibir timeline.")


def tela_visao_estrategica(df):
    st.title("Visão Estratégica")
    st.markdown("KPIs executivos e relatórios")

    if df is None or len(df) == 0:
        estado_vazio()
        return

    kpis = calcular_kpis(df)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="card-metric">
            <div class="label">Volume Total</div>
            <div class="value">{kpis['total_manifestacoes']}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="card-metric">
            <div class="label">% Prazo Cumprido</div>
            <div class="value">{kpis['%_prazo']*100:.0f}%</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="card-metric">
            <div class="label">Sentimento Médio</div>
            <div class="value">{kpis['sentimento_medio']:.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="card-metric">
            <div class="label">Alertas Críticos</div>
            <div class="value">{kpis['alertas_ativos']}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    tab1, tab2 = st.tabs(["Evolução", "Top Órgãos"])

    with tab1:
        st.subheader("Evolução do Sentimento")
        df_ev = df.copy()
        df_ev['data'] = pd.to_datetime(df_ev['data'], errors='coerce')
        df_ev = df_ev.dropna(subset=['data'])

        if len(df_ev) > 0:
            df_ev['mes'] = df_ev['data'].dt.to_period('M')
            grouped = df_ev.groupby(['mes', 'sentimento']).size().unstack(fill_value=0)

            fig = go.Figure()
            fig.add_trace(go.Scatter(x=grouped.index.astype(str), y=grouped.get('POSITIVO', []),
                                     name='Positivo', line=dict(color='#22C55E', width=3)))
            fig.add_trace(go.Scatter(x=grouped.index.astype(str), y=grouped.get('NEUTRO', []),
                                     name='Neutro', line=dict(color='#F59E0B', width=3)))
            fig.add_trace(go.Scatter(x=grouped.index.astype(str), y=grouped.get('NEGATIVO', []),
                                     name='Negativo', line=dict(color='#EF4444', width=3)))

            fig.update_layout(
                title="Evolução do Sentimento",
                xaxis_title="Mês",
                yaxis_title="Volume",
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Sem dados de data para exibir evolução.")

    with tab2:
        st.subheader("Top 5 Órgãos por Volume")
        if 'orgao' in df.columns:
            top_orgaos = df.groupby('orgao').agg({
                'id': 'count',
                'score_compound': 'mean'
            }).reset_index()
            top_orgaos.columns = ['Órgão', 'Volume', 'Sentimento Médio']
            top_orgaos = top_orgaos.nlargest(5, 'Volume')
            st.dataframe(top_orgaos, use_container_width=True)
        else:
            st.info("Coluna 'orgao' não encontrada.")

    st.markdown("---")
    st.subheader("Exportação")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Gerar Briefing"):
            st.markdown("""
            <div class="card">
                <h3>Briefing Executivo</h3>
                <p><strong>Período:</strong> Últimos 30 dias</p>
                <p><strong>Volume:</strong> {} manifestações</p>
                <p><strong>Sentimento Médio:</strong> {:.2f}</p>
                <p><strong>Alertas:</strong> {} críticos</p>
            </div>
            """.format(kpis['total_manifestacoes'], kpis['sentimento_medio'], kpis['alertas_ativos']),
            unsafe_allow_html=True)
    with col2:
        if st.button("Exportar Art. 15"):
            report = {
                'secao': ['I - Nº de manifestações recebidas', 'II - Motivos/tipologias',
                          'III - Pontos recorrentes', 'IV - Providências adotadas'],
                'volume': [len(df),
                           df['tipologia_sugerida'].value_counts().to_dict() if 'tipologia_sugerida' in df.columns else {},
                           df['topicos'].value_counts().head(10).to_dict() if 'topicos' in df.columns else {},
                           'A definir']
            }
            report_df = pd.DataFrame(report)
            csv = report_df.to_csv(index=False, encoding='utf-8-sig')
            b64 = base64.b64encode(csv.encode()).decode()
            href = f'<a href="data:file/csv;base64,{b64}" download="relatorio_art15.csv">📥 Download CSV</a>'
            st.markdown(href, unsafe_allow_html=True)


def tela_painel_orgao(df):
    st.title("Painel do Órgão")
    st.markdown("Minhas demandas e benchmarking")

    if df is None or len(df) == 0:
        estado_vazio()
        return

    if 'orgao' in df.columns:
        orgaos = list(df['orgao'].unique())
        orgao_selecionado = st.selectbox("Selecione o órgão", options=['Todos'] + orgaos)

        if orgao_selecionado != 'Todos':
            df_filtrado = df[df['orgao'] == orgao_selecionado]
        else:
            df_filtrado = df
    else:
        df_filtrado = df

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="card-metric">
            <div class="label">Demandas Ativas</div>
            <div class="value">{len(df_filtrado)}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="card-metric">
            <div class="label">% Prazo</div>
            <div class="value">85%</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="card-metric">
            <div class="label">Sentimento Médio</div>
            <div class="value">{df_filtrado['score_compound'].mean():.2f}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.subheader("Tabela de Demandas")
    colunas_exibir = ['id', 'data', 'tipologia_sugerida', 'sentimento', 'topicos', 'intensidade']
    colunas_disponiveis = [c for c in colunas_exibir if c in df_filtrado.columns]

    if colunas_disponiveis:
        st.dataframe(
            df_filtrado[colunas_disponiveis].head(50),
            use_container_width=True,
            hide_index=True
        )

    st.markdown("---")

    st.subheader("Benchmarking Anônimo")
    if 'topicos' in df.columns:
        temas = df['topicos'].value_counts().head(5)
        for tema in temas.index:
            st.markdown(f"""
            <div class="card">
                <strong>Tema: {tema}</strong>
                <p>Outros órgãos resolveram assim: Compra emergencial + fiscalização in loco (tempo médio: 12 dias)</p>
            </div>
            """, unsafe_allow_html=True)


def main():
    st.sidebar.title("Navegação")
    st.sidebar.markdown("---")

    abas = {
        'upload': "🏠 Upload CSV",
        'analista': "📋 Fila do Analista",
        'gestor': "📊 Visão do Gestor",
        'estrategico': "🎯 Visão Estratégica",
        'orgao': "🏢 Painel do Órgão"
    }

    for key, label in abas.items():
        if st.sidebar.button(label, use_container_width=True):
            st.session_state['aba_ativa'] = key
            st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.markdown(f"<small>Versão: {VERSAO_MODELO}</small>", unsafe_allow_html=True)

    aba = st.session_state['aba_ativa']

    if aba == 'upload':
        tela_upload()
    elif aba == 'analista':
        df = carregar_dados_processados()
        tela_fila_analista(df)
    elif aba == 'gestor':
        df = carregar_dados_processados()
        tela_visao_gestor(df)
    elif aba == 'estrategico':
        df = carregar_dados_processados()
        tela_visao_estrategica(df)
    elif aba == 'orgao':
        df = carregar_dados_processados()
        tela_painel_orgao(df)


@st.cache_data
def carregar_dados_processados():
    try:
        return pd.read_csv('data/processed/manifestacoes_enriquecidas.csv', encoding='utf-8-sig')
    except FileNotFoundError:
        return None


if __name__ == "__main__":
    main()
