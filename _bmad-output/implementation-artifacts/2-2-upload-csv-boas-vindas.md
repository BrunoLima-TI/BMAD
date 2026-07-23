# Story 2.2: Tela de Upload CSV e Boas-Vindas

Status: ready-for-dev

## Story

As a analista,
I want uma tela inicial com upload de CSV e preview dos dados,
so that eu possa carregar minhas manifestações para análise.

## Acceptance Criteria

1. **Given** o usuário acessa a aplicação
   **When** a tela inicial carrega
   **Then** exibe título "Bem-vindo ao OGE-Insight", subtítulo explicativo e botão "Upload CSV"
   **And** uma zona de drag & drop aceita arquivos .csv

2. **Given** o usuário seleciona um CSV válido
   **When** o arquivo é carregado
   **Then** as primeiras 5 linhas são exibidas em preview
   **And** o botão "Processar" fica habilitado

3. **Given** o usuário clica em "Processar"
   **When** o processamento é iniciado
   **Then** exibe spinner "Analisando manifestações..."
   **And** ao concluir, redireciona para a aba "Fila do Analista"
   **And** exibe toast "CSV processado com sucesso! N manifestações analisadas."

4. **Given** o CSV tem colunas obrigatórias ausentes
   **When** a validação falha
   **Then** exibe mensagem de erro específica e botão "Tentar novamente"

## Tasks / Subtasks

- [ ] Implementar zona de upload (st.file_uploader)
- [ ] Implementar validação de colunas (id, texto)
- [ ] Implementar preview de 5 linhas (st.dataframe)
- [ ] Implementar botão "Processar" com spinner
- [ ] Implementar toast de sucesso
- [ ] Implementar estados de erro

## Dev Notes

### Implementação

```python
import streamlit as st
import pandas as pd
import os
import time

def tela_upload():
    st.title("Bem-vindo ao OGE-Insight")
    st.markdown("Plataforma de Análise de Sentimento e Temas para a Ouvidoria Geral do Estado da Bahia")
    
    st.markdown("---")
    
    # Upload zone
    uploaded_file = st.file_uploader(
        "Arraste seu arquivo CSV aqui ou clique para selecionar",
        type=['csv'],
        help="Formato: CSV com colunas id, texto (e opcionalmente data, orgao, municipio, canal)"
    )
    
    if uploaded_file is None:
        st.info("Nenhum arquivo selecionado. Selecione um CSV para começar.")
        return None
    
    # Carregar e validar
    try:
        df = pd.read_csv(uploaded_file, encoding='utf-8-sig')
        
        # Validar colunas obrigatórias
        colunas_obrigatorias = ['id', 'texto']
        colunas_faltando = [c for c in colunas_obrigatorias if c not in df.columns]
        
        if colunas_faltando:
            st.error(f"Colunas obrigatórias ausentes: {colunas_faltando}")
            st.button("Tentar novamente", type="primary")
            return None
        
        # Preview
        st.success(f"✅ Arquivo carregado: {len(df)} manifestações")
        st.dataframe(df.head(), use_container_width=True)
        
        # Botão processar
        if st.button("Processar", type="primary"):
            with st.spinner("Analisando manifestações..."):
                # Salvar CSV
                os.makedirs('data/raw', exist_ok=True)
                df.to_csv('data/raw/manifestacoes_normalizado.csv', index=False, encoding='utf-8-sig')
                
                # Simular processamento
                time.sleep(1)
                
                st.session_state['df'] = df
                st.session_state['dados_carregados'] = True
                
                st.toast(f"CSV processado com sucesso! {len(df)} manifestações analisadas.", icon="✅")
                time.sleep(2)
                
                # Redirecionar para aba Analista
                st.session_state['aba_ativa'] = 'analista'
        
        return df
        
    except Exception as e:
        st.error(f"Erro ao processar arquivo: {str(e)}")
        st.button("Tentar novamente", type="primary")
        return None
```

### Referências

- [Source: _bmad-output/planning-artifacts/epics.md#Story-2.2]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/EXPERIENCE_Bruno.md#Component-Patterns]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/DESIGN_Bruno.md#Components]

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- `app/app.py` (UPDATE)
