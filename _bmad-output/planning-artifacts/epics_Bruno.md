---
stepsCompleted: ["req-extraction", "epics-design", "stories-creation"]
inputDocuments:
  - "_bmad-output/planning-artifacts/prds/prd-bmad-2026-07-15/prd.md"
  - "_bmad-output/planning-artifacts/architecture/architecture-bmad-2026-07-21/ARCHITECTURE-SPINE-Bruno.md"
  - "_bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/DESIGN_Bruno.md"
  - "_bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/EXPERIENCE_Bruno.md"
---

# OGE-Insight - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for OGE-Insight, decomposing the requirements from the PRD, UX Design, and Architecture requirements into implementable stories.

## Requirements Inventory

### Functional Requirements

FR-01: Classificar automaticamente tipologia (6 classes: Denúncia, Reclamação, Sugestão, Elogio, Solicitação, Informação)
FR-02: Classificar sentimento em 3 classes (Negativo, Neutro, Positivo) + intensidade (1-5)
FR-03: Extrair tópicos/temas recorrentes
FR-04: Classificação deve ocorrer em batch (após upload CSV)
FR-05: Exibir classificação sugerida (tipologia, sentimento, tópicos, trechos destacados)
FR-06: Analista deve poder confirmar ou corrigir a classificação sugerida
FR-07: Reclassificação em lote (reprocessamento) sob demanda
FR-08: Detectar pico de sentimento negativo por órgão/tema
FR-09: Detectar tema emergente (crescimento acelerado)
FR-10: Alertar risco de SLA (% manifestações com prazo vencendo)
FR-11: Alertas visíveis no dashboard (sem WhatsApp/e-mail no MVP)
FR-12: Gestão de ciclo de vida de alertas
FR-13: Dashboard Analista — fila priorizada por score de risco
FR-14: Dashboard Gestor — heatmap, alertas, fire view
FR-15: Visão Estratégica — KPIs, Briefing, consulta ad-hoc
FR-16: Painel Órgão Fiscalizado — feed de demandas
FR-17: Gerar rascunho estruturado do Relatório Art. 15
FR-18: Narrativa sugerida para relatório (template editável, sem LLM no MVP)
FR-19: Exportação em CSV (MVP) / PDF e Word (visão futura)
FR-20: Dados pré-preenchidos a partir do CSV processado
FR-21: Rastro de quem confirmou/corrigiu cada classificação
FR-22: Exportação de auditoria (CSV)
FR-23: Anonimização de dados sensíveis na exibição

### NonFunctional Requirements

NFR-01: Processamento de lote CSV em < 30s para 1000 manifestações
NFR-02: Streamlit carrega dashboard em < 3s
NFR-03: Interface responsiva (1024px+)
NFR-04: Zero dependência de nuvem — roda 100% local
NFR-05: Código em Python 3.14
NFR-06: Dados anonimizados antes de qualquer processamento
NFR-07: Badges semânticos com cor + texto (não apenas cor)
NFR-08: Navegação por teclado (Tab, Enter, Escape)
NFR-09: Contraste WCAG 2.1 AA
NFR-10: Código testável com pytest (módulos separados)
NFR-11: CSV como única fonte de dados e estado
NFR-12: Separar responsabilidades em módulos independentes
NFR-13: Cada pipeline script roda standalone (sem orquestrador)

### Additional Requirements

- ARQ-01: CSV como contrato entre camadas (schema fixo de entrada e saída)
- ARQ-02: Pipelines rodam via `python src/script.py`, sem orquestrador
- ARQ-03: VADER + regras léxicas para sentimento e tipologia (sem ML treinado)
- ARQ-04: Streamlit single-page com st.tabs para 4 visões
- ARQ-05: Dependências estritas de módulo (regras.py zero dependências)
- ARQ-06: Estrutura de diretórios: src/, app/, data/, assets/, .streamlit/
- ARQ-07: Stacks: Python 3.14, Streamlit, vaderSentiment, pandas, plotly, scikit-learn, nltk
- ARQ-08: Tipologia via dicionário de palavras-chave em regras.py
- ARQ-09: Tópicos via CountVectorizer bigramas + stopwords PT + min_df=2
- ARQ-10: Sentimento via VADER compound score
- ARQ-11: Streamlit com st.cache_data e st.session_state['df']
- ARQ-12: requirements.txt com dependências

### UX Design Requirements

UX-DR01: Implementar paleta de cores (azul #1B3A5C, verde #2E7D32, âmbar #F5A623) em componentes Streamlit
UX-DR02: Implementar paleta semântica (vermelho erro, âmbar warning, verde success, azul info, cinza muted)
UX-DR03: Aplicar tipografia Inter como fonte padrão do sistema
UX-DR04: Implementar escala tipográfica (h1, h2, h3, body, small, mono)
UX-DR05: Implementar sistema de espaçamento e layout (cards, gaps, paddings, border-radius)
UX-DR06: Implementar elevação com sombras e bordas (card, hover, modal, dropdown)
UX-DR07: Implementar shapes (card rounded-xl, badge rounded-full, button rounded-lg, input rounded-lg)
UX-DR08: Implementar componente Card (bg-white, shadow, border, hover efeito)
UX-DR09: Implementar variantes de Button (primary, secondary, ghost, danger, icon)
UX-DR10: Implementar variantes de Badge (critical, warning, success, info, neutral)
UX-DR11: Implementar Card Metric (label, valor, variação)
UX-DR12: Implementar Card Manifestação (fila do analista com badge, info, sentimento, ações)
UX-DR13: Implementar Upload CSV (drag & drop + preview + processar)
UX-DR14: Implementar Fila Priorizada (cards ordenados por score de risco)
UX-DR15: Implementar Painel Lateral (slide-in com classificação, explicação, ações)
UX-DR16: Implementar FiltroBar (período, órgão, município, tipo, sentimento, tópico)
UX-DR17: Implementar KPI Card (ícone, label, valor, variação, tooltip)
UX-DR18: Implementar Heatmap Grid (grid de cards com cor semântica por sentimento)
UX-DR19: Implementar Timeline de Sentimento (gráfico plotly 3 séries)
UX-DR20: Implementar Tabela de Manifestações (colunas, ordenação, busca, paginação)
UX-DR21: Implementar estados globais (LOADING, EMPTY, ERROR, STALE)
UX-DR22: Implementar estados de upload (IDLE, DRAGGING, PREVIEW, PROCESSING, SUCCESS, ERROR)
UX-DR23: Implementar estados de card na fila (PENDING, CONFIRMING, CONFIRMED, CORRECTING, CORRECTED)
UX-DR24: Implementar feedback visual em interações (click, hover, focus)
UX-DR25: Implementar acessibilidade WCAG 2.1 AA (contraste, ARIA, foco visível, teclado)
UX-DR26: Implementar responsividade (≥1280px, 1024-1279px, <1024px, <768px)
UX-DR27: Implementar voice and tone (microcopy claro, humano, confiável)
UX-DR28: Implementar Flow 0 — Upload CSV (boas-vindas, upload, preview, processar)
UX-DR29: Implementar Flow 1 — Fila Priorizada do Analista (cards, painel lateral, confirmar/corrigir)
UX-DR30: Implementar Flow 2 — Visão do Gestor (heatmap, alertas, timeline)
UX-DR31: Implementar Flow 3 — Visão Estratégica (KPIs, briefing, exportar)
UX-DR32: Implementar Flow 4 — Painel do Órgão (demandas, benchmark, sazonalidade)

### FR Coverage Map

| FR | Epic |
|----|------|
| FR-01 a FR-07 | Epic 1 — Pipeline de Processamento |
| FR-21 a FR-23 | Epic 1 — Pipeline de Processamento |
| FR-08 a FR-20 | Epic 2 — Dashboards Interativos |

## Epic List

### Epic 1: Pipeline de Processamento de Manifestações
O usuário carrega um CSV com manifestações e o sistema classifica automaticamente tipologia (6 classes), sentimento (3 classes + intensidade 1-5) e extrai tópicos recorrentes, gerando um CSV enriquecido com rastro de auditoria e anonimização.
**FRs cobertos:** FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07, FR-21, FR-22, FR-23

### Epic 2: Dashboards Interativos e Identidade Visual
O usuário visualiza, filtra e interage com os dados processados em 4 dashboards (Analista, Gestor, Ouvidoria, Órgão) com identidade visual completa, alertas de anomalias, exportação de relatórios e experiência acessível.
**FRs cobertos:** FR-08, FR-09, FR-10, FR-11, FR-12, FR-13, FR-14, FR-15, FR-16, FR-17, FR-18, FR-19, FR-20

## Epic 1: Pipeline de Processamento de Manifestações

Pipeline de 3 estágios (ingestão → processamento → auditoria) que transforma CSV bruto em CSV enriquecido com classificação de tipologia, sentimento e tópicos.

### Story 1.1: Módulo de Regras Léxicas

As a desenvolvedor,
I want um módulo `regras.py` com dicionários de palavras-chave e funções de classificação puras,
So that o sistema possa classificar tipologia sem dependências externas.

**Acceptance Criteria:**

**Given** um dicionário TIPOLOGIA_KEYWORDS com listas de palavras-chave para cada uma das 6 classes (Denúncia, Reclamação, Sugestão, Elogio, Solicitação, Informação)
**When** a função `classificar_tipologia(texto)` é chamada com um texto de manifestação
**Then** ela retorna a classe com mais matches de palavras-chave, ou "Nao Classificado" se nenhuma palavra for encontrada
**And** o módulo não importa nenhuma biblioteca externa — apenas builtins Python

**Given** uma palavra-chave aparece em múltiplas classes
**When** a contagem de matches é calculada
**Then** a classe com maior contagem vence
**And** em caso de empate, retorna a primeira classe em ordem de prioridade (Denúncia > Reclamação > Solicitação > Informação > Sugestão > Elogio)

---

### Story 1.2: Utilitários de Processamento

As a desenvolvedor,
I want um módulo `utils.py` com funções de análise de sentimento (VADER), extração de tópicos (CountVectorizer) e carregamento de CSV,
So that o pipeline de processamento possa reutilizar essas operações.

**Acceptance Criteria:**

**Given** um texto de manifestação
**When** `aplicar_vader(texto)` é chamado
**Then** retorna um dict com `compound` (float -1 a 1), `sentimento` (POSITIVO/NEGATIVO/NEUTRO) e `intensidade` (int 1-5)
**And** compound >= 0.05 é POSITIVO, compound <= -0.05 é NEGATIVO, else NEUTRO
**And** intensidade = round(abs(compound) * 5)

**Given** uma lista de textos de manifestações
**When** `extrair_topicos(textos, min_df=2)` é chamado
**Then** retorna uma lista de strings com os bigramas mais frequentes por texto, separados por "; "
**And** usa CountVectorizer com ngram_range=(1,2) e stopwords em português do nltk

**Given** um caminho de arquivo CSV válido
**When** `carregar_csv(caminho)` é chamado
**Then** retorna um DataFrame pandas com validação das colunas obrigatórias (id, texto)
**And** levanta ValueError se colunas obrigatórias estiverem faltando

---

### Story 1.3: Ingestão e Validação de CSV

As a analista,
I want um script `ingestao.py` que valide e normalize o CSV de entrada,
So que eu possa carregar manifestações com formato padronizado.

**Acceptance Criteria:**

**Given** um arquivo CSV com colunas id, texto e opcionalmente data, orgao, municipio, canal, tipologia_declarada
**When** `python src/ingestao.py manifestacoes.csv` é executado
**Then** o CSV é validado (colunas obrigatórias presentes, encoding UTF-8)
**And** normalizado (datas convertidas para YYYY-MM-DD, strings trimadas)
**And** salvo em `data/raw/manifestacoes_normalizado.csv`

**Given** um CSV com colunas obrigatórias faltando
**When** a validação é executada
**Then** uma mensagem de erro clara é exibida: "Colunas obrigatórias ausentes: [lista]"
**And** o script retorna código 1

**Given** o script é executado sem argumentos
**When** ocorre a execução
**Then** exibe instruções de uso: "Uso: python src/ingestao.py <caminho_csv>"

---

### Story 1.4: Pipeline de Enriquecimento

As a analista,
I want um script `processamento.py` que leia o CSV normalizado, aplique VADER + regras léxicas + tópicos e gere um CSV enriquecido,
So que eu tenha manifestações classificadas automaticamente.

**Acceptance Criteria:**

**Given** o arquivo `data/raw/manifestacoes_normalizado.csv` existe
**When** `python src/processamento.py` é executado
**Then** cada manifestação recebe: tipologia_sugerida, score_compound, sentimento, intensidade, topicos
**And** o resultado é salvo em `data/processed/manifestacoes_enriquecidas.csv`
**And** o CSV de saída contém todas as colunas de entrada + as novas colunas enriquecidas

**Given** uma manifestação tem tipologia_declarada no CSV de entrada
**When** a classificação por regras não encontra matches
**Then** tipologia_sugerida usa o valor de tipologia_declarada como fallback

**Given** o processamento é concluído
**When** o script termina
**Then** exibe: "Processamento concluído. N manifestações enriquecidas em Xs."

---

### Story 1.5: Anonimização e Auditoria

As a analista,
I want que dados sensíveis sejam anonimizados e que cada classificação tenha rastro de auditoria,
So que a plataforma esteja em conformidade com LGPD e permita rastreabilidade.

**Acceptance Criteria:**

**Given** um CSV com dados sensíveis (nomes, CPF, endereços)
**When** o processamento é executado
**Then** ocorre anonimização via NER básico (substituição de nomes próprios por [NOME], emails por [EMAIL])
**And** o texto original anonimizado é salvo em coluna separada
**And** o texto bruto nunca é persistido

**Given** uma manifestação é classificada
**When** o processamento termina
**Then** o CSV enriquecido inclui colunas: versao_modelo ("v1.0.0"), timestamp_processamento, hash_texto (SHA256 do texto original)
**And** cada linha tem um identificador único rastreável até o CSV de entrada

## Epic 2: Dashboards Interativos e Identidade Visual

Streamlit com 4 dashbacks completos, identidade visual (cores, tipografia, componentes), estados, acessibilidade e responsividade.

### Story 2.1: Configuração do Projeto e Ambiente Streamlit

As a desenvolvedor,
I want configurar o projeto com requirements.txt, .gitignore, .streamlit/config.toml e a estrutura de diretórios,
So que o ambiente esteja pronto para desenvolvimento.

**Acceptance Criteria:**

**Given** a raiz do projeto oge-insight/
**When** a configuração é aplicada
**Then** requirements.txt contém: streamlit, pandas, plotly, vaderSentiment, scikit-learn, nltk
**And** .gitignore ignora data/raw/, data/processed/, __pycache__/, .venv/
**And** .streamlit/config.toml define tema claro com primaryColor=#1B3A5C, backgroundColor=#F8FAFC, font=sans serif
**And** assets/style.css é criado com regras CSS base para a aplicação
**And** app/app.py existe com importações básicas e st.set_page_config

---

### Story 2.2: Tela de Upload CSV e Boas-Vindas

As a analista,
I want uma tela inicial com upload de CSV e preview dos dados,
So que eu possa carregar minhas manifestações para análise.

**Acceptance Criteria:**

**Given** o usuário acessa a aplicação
**When** a tela inicial carrega
**Then** exibe título "Bem-vindo ao OGE-Insight", subtítulo explicativo e botão "Upload CSV"
**And** uma zona de drag & drop aceita arquivos .csv

**Given** o usuário seleciona um CSV válido
**When** o arquivo é carregado
**Then** as primeiras 5 linhas são exibidas em preview
**And** o botão "Processar" fica habilitado

**Given** o usuário clica em "Processar"
**When** o processamento é iniciado
**Then** exibe spinner "Analisando manifestações..."
**And** ao concluir, redireciona para a aba "Fila do Analista"
**And** exibe toast "CSV processado com sucesso! N manifestações analisadas."

**Given** o CSV tem colunas obrigatórias ausentes
**When** a validação falha
**Then** exibe mensagem de erro específica e botão "Tentar novamente"

---

### Story 2.3: Dashboard Analista — Fila Priorizada

As a analista de ouvidoria,
I want uma fila priorizada por risco com cards de manifestação e painel lateral de detalhes,
So que eu possa triar rapidamente as manifestações mais críticas.

**Acceptance Criteria:**

**Given** o CSV enriquecido está carregado
**When** a aba "Fila do Analista" é aberta
**Then** exibe cards ordenados por score de risco (intensidade × sentimento negativo)
**And** cada card mostra: badge de risco (🔴/🟡/🟢), ID resumido, órgão, data, sentimento (ícone+cor) e tópico principal

**Given** o analista clica em um card
**When** o painel lateral abre
**Then** exibe classificação sugerida (tipologia, sentimento, intensidade, tópicos)
**And** exibe trechos destacados do texto original com justificativa da classificação
**And** exibe botões [Confirmar] e [Corrigir]

**Given** o analista clica em [Confirmar]
**When** a ação é concluída
**Then** o card exibe badge verde "Confirmado" + timestamp
**And** o registro fica desabilitado para nova ação

**Given** o analista clica em [Corrigir]
**When** o dropdown de correção é aberto
**Then** permite selecionar nova tipologia, sentimento ou tópicos
**And** ao salvar, exibe badge âmbar "Corrigido" + label com a nova classificação

**Given** não há manifestações carregadas
**When** a aba é aberta
**Then** exibe "Nenhuma manifestação encontrada. Faça upload de um CSV para começar."

---

### Story 2.4: Dashboard Gestor — Heatmap e Alertas

As a coordenador da rede,
I want uma visão geral com heatmap de ouvidorias, alertas de anomalias e timeline de sentimento,
So que eu possa monitorar a rede de 302 ouvidorias em tempo real.

**Acceptance Criteria:**

**Given** dados enriquecidos carregados
**When** a aba "Visão do Gestor" é aberta
**Then** exibe 4 KPIs no topo: Total Manifestações, Sentimento Médio, % Prazo, Alertas Ativos
**And** cada KPI mostra ícone semântico, label, valor e variação com tooltip

**Given** a aba Heatmap é selecionada
**When** os dados são renderizados
**Then** exibe grid de cards por órgão com cor de fundo semântica (verde → âmbar → vermelho) conforme sentimento médio
**And** cada card mostra sigla do órgão e volume de manifestações
**And** campo de busca por nome/sigla no topo filtra o grid

**Given** um alerta de pico de sentimento negativo é detectado
**When** a aba Alertas é selecionada
**Then** exibe cards de alerta com severidade (🔴/🟡/🟢), métrica disparadora, valor atual e ação sugerida
**And** alertas são detectados quando crescimento > 2σ em 24h + sentimento médio < -0.7

**Given** a aba Timeline é selecionada
**When** os dados são renderizados
**Then** exibe gráfico de linhas (plotly) com 3 séries: Negativo, Neutro, Positivo ao longo do tempo
**And** tooltip ao hover mostra data, % cada sentimento e volume total

---

### Story 2.5: Visão Estratégica — KPIs e Exportador

As a ouvidora geral,
I want uma visão executiva com KPIs estratégicos e gerador de briefing,
So que eu possa tomar decisões e prestar contas rapidamente.

**Acceptance Criteria:**

**Given** dados carregados
**When** a aba "Visão Estratégica" é aberta
**Then** exibe 4 KPIs: Volume Total, % Prazo Cumprido, Sentimento Médio da Rede, Alertas Críticos
**And** exibe gráfico "Evolução do Sentimento" (12 meses, 3 séries)
**And** exibe tabela "Top 5 Órgãos por Volume" com sentimento médio

**Given** o usuário clica em "Gerar Briefing"
**When** o modal abre
**Then** exibe preview do briefing com período, KPIs e observações editáveis
**And** botão [Exportar PDF] gera download do relatório

**Given** o usuário clica em "Exportar Art. 15"
**When** a exportação é solicitada
**Then** gera CSV com estrutura do Relatório Anual de Gestão (volume, motivos, pontos recorrentes, providências)
**And** disponibiliza para download

---

### Story 2.6: Painel do Órgão — Minhas Demandas

As a gestor de órgão fiscalizado,
I want um feed de demandas encaminhadas ao meu órgão com visão agregada e benchmarking,
So que eu possa priorizar ações e responder no prazo.

**Acceptance Criteria:**

**Given** dados carregados
**When** a aba "Meu Órgão" é aberta
**Then** exibe 3 KPIs: Demandas Ativas, % Prazo, Sentimento Médio
**And** exibe tabela de demandas com colunas: ID, Data, Tipo, Sentimento, Tema, Prazo, Status
**And** tabela permite ordenação por qualquer coluna, busca por texto livre e paginação (20, 50, 100)

**Given** o usuário clica em uma demanda
**When** o painel lateral abre
**Then** exibe detalhes completos da manifestação
**And** exibe sugestão de resposta baseada em precedentes do mesmo tema

**Given** a aba Benchmarking é selecionada
**When** os dados são carregados
**Then** exibe cards anônimos "Outros órgãos resolveram [tema] assim:" com solução e tempo médio de resolução

---

### Story 2.7: Identidade Visual — Cores, Tipografia e Componentes Base

As a desenvolvedor,
I want aplicar a identidade visual completa (cores, tipografia, badges, cards, botões, métricas),
So que o sistema tenha aparência profissional e consistente.

**Acceptance Criteria:**

**Given** o tema Streamlit está configurado
**When** a aplicação carrega
**Then** a paleta de cores é aplicada: primary #1B3A5C, secondary #2E7D32, accent #F5A623, fundo #F8FAFC
**And** badges semânticos são implementados com cor + texto (🔴 crítico/🟡 atenção/🟢 sucesso/🔵 info)
**And** cards usam bg-white, shadow-sm, border, rounded-xl com hover shadow-md
**And** botões têm variantes: primary (bg-blue-900), secondary (borda), ghost (texto), danger (red)

**Given** um KPI precisa ser exibido
**When** o componente CardMetric é renderizado
**Then** mostra label em uppercase small, valor em destaque (text-2xl), variação com cor semântica
**And** tooltip explicativo no hover

---

### Story 2.8: Estados, Acessibilidade e Responsividade

As a usuário,
I want que a aplicação seja acessível, responsiva e tenha feedback visual em todos os estados,
So que eu possa usar em diferentes dispositivos com confiança.

**Acceptance Criteria:**

**Given** a aplicação está carregando dados
**When** há latência
**Then** skeleton cards (linhas cinza pulsando) são exibidos durante o carregamento

**Given** um erro ocorre no carregamento
**When** a falha é detectada
**Then** exibe card vermelho com mensagem "Não foi possível carregar. Tente novamente." + botão de retry

**Given** dados estão desatualizados (>5 min)
**When** o dashboard está visível
**Then** exibe badge "Dados das {hora}" + botão "Atualizar"

**Given** a aplicação é usada por teclado
**When** o usuário navega com Tab
**Then** todos os elementos interativos recebem foco visível (ring azul)
**And** Escape fecha painel lateral
**And** Enter/Space ativa botões

**Given** a tela é redimensionada
**When** largura < 1024px
**Then** layout adapta para mobile: cards empilhados, filtros verticais, botões full-width
**And** tabelas têm scroll horizontal
**And** painel lateral ocupa tela cheia

**Given** uma ação é concluída com sucesso
**When** o feedback é exibido
**Then** toast com badge verde "Feito!" + mensagem clara é mostrado
