---
title: "PRD: Plataforma OGE-Insight — Análise de Sentimento e Temas para Ouvidoria Geral do Estado da Bahia"
status: draft
created: "2026-07-15"
updated: "2026-07-15"
project: "bmad"
author: "Bruno"
intent: "create"
source_brief: "../briefs/brief-bmad-2026-07-15/brief.md"
source_addendum: "../briefs/brief-bmad-2026-07-15/addendum.md"
---

# PRD: Plataforma OGE-Insight — Análise de Sentimento e Temas para Ouvidoria Geral do Estado da Bahia

## 1. Visão Geral do Produto

### 1.1 Resumo Executivo

A **Plataforma OGE-Insight** é um módulo analítico acoplado ao **TAG (Sistema de Ouvidoria e Gestão Pública)** que classifica automaticamente cada manifestação na entrada (tipologia Lei 13.460/2017 + sentimento + temas recorrentes), gera dashboards operacionais para analistas e gestores, alertas de anomalias em tempo real e insumos automatizados para o **Relatório Anual de Gestão (Art. 15, Lei 13.460/2017)**.

**Problema**: 302 ouvidorias especializadas + OGE central recebem milhares de manifestações/ano. Leitura 100% manual por analistas humanos cria gargalo de escala: impossível detectar padrões de sentimento, temas emergentes ou picos de insatisfação em tempo hábil para ação preventiva.

**Solução**: IA soberana (deploy Gov.br), adaptada ao vocabulário administrativo baiano, com explicabilidade nativa (SHAP + regras léxicas), integração TAG nativa e geração direta dos artefatos legais exigidos.

### 1.2 Objetivos do MVP (6 meses)

| Objetivo | Métrica de Sucesso |
|----------|-------------------|
| Classificar automaticamente ≥ 80% das manifestações na entrada | F1 macro tipologia ≥ 0,90; F1 macro sentimento ≥ 0,85 |
| Reduzir tempo de triagem do analista | ≤ 5 min/manifestação (vs. ~15 min hoje) |
| Detectar surtos/emergrências em tempo real | Alerta < 1h do pico; antecedência ≥ 7 dias vs. relatório anual |
| Automatizar Relatório Art. 15 | Rascunho 90% pronto em ≤ 5 dias-homem (vs. 60 hoje) |
| Adoção pela força de trabalho | ≥ 60% analistas ativos/dia no dashboard |

### 1.3 Fora do Escopo (MVP)

- Classificação de urgência/risco (risco de vida, corrupção) — requer rotulagem especializada
- Análise de providências (NLP sobre texto de resposta do órgão) — v1.1
- Chatbot para cidadão — produto distinto
- Modelagem preditiva de reincidência de manifestante — LGPD sensível
- Integração canais externos (WhatsApp, 156, portal) — já alimentam TAG

---

## 2. User Journeys (Journey-Led)

### UJ-1: Maria — Analista de Ouvidoria (OGE / Especializadas)

> **Contexto**: Maria, 3 anos OGE, ~40 manifs/dia, meta: responder no prazo (8-60 dias) com qualidade.

| Etapa | Ação Hoje | Dor | Solução MVP |
|-------|-----------|-----|-------------|
| 1. Login → Fila | Abre TAG, vê lista cronológica | Não vê risco, sentimento, tema | **Fila priorizada por risco** (score = sentimento neg × urgência temática × SLA) |
| 2. Escolhe qual pegar | Clica no topo (mais antiga) | Pega "solicitação simples" enquanto "denúncia grave" espera | **Badges visuais**: 🔴 Crítico / 🟡 Atenção / 🟢 Rotina + tópico principal |
| 3. Abre manifestação | Lê texto, anexos, histórico | Lê tudo p/ classificar tipologia (6 classes) | **Classificação sugerida** (tipologia + confiança) + destaque trechos-chave |
| 4. Sente o tom | Intuição: "cidadão está bravo?" | Sentimento invisível; prioriza errado | **Sentimento** (Neg/Neu/Pos + intensidade 1-5) + emoção dominante |
| 5. Decide ação | Reclassifica? Diligência? Encaminha? | Tempo em dúvida; retrabalho | **Ações recomendadas** baseadas em tipologia+sentimento+tópico |
| 6. Confia / Corrige | Caixa preta | Não confia em IA | **Explicabilidade**: "Classificou Denúncia por: 'desvio verba', 'licitação' — veja trechos" → [Confirmar] / [Corrigir] |
| 7. Fim do dia | Planilha manual | Cansaço; dados parciais | **Resumo automático**: "Triou 38: 12 Denúncias, 15 Reclamações... 3 alertas gerados" |

**Critérios de Aceitação UJ-1**:
- AC-UJ1-1: Fila carrega em < 2s com 100+ itens, ordenada por score de risco
- AC-UJ1-2: Cada item mostra badge risco + tópico principal + sentimento (ícone + cor)
- AC-UJ1-3: Ao clicar, painel lateral mostra classificação sugerida (tipologia, sentimento, tópicos) com confiança % e trechos destacados
- AC-UJ1-4: Botão [Confirmar] / [Corrigir] registra feedback e atualiza modelo na próxima retreinamento
- AC-UJ1-5: Resumo diário gerado automaticamente ao final do expediente

---

### UJ-2: Carlos — Coordenador da Rede (302 Ouvidorias Especializadas)

> **Pior Cenário**: Segunda 8h30, chuva, TAG lento, reunião Ouvidora 10h. Não sabe o que falar.

| Etapa | Pior Cenário Hoje | Solução MVP |
|-------|-------------------|-------------|
| 1. Prepara reunião | CSV → Excel → Tabela dinâmica → 40 min + TAG trava | **Dashboard Gestor < 3s**: Heatmap 302 × sentimento, top 10 temas, SLA % por órgão |
| 2. Monitora rede | Liga p/ 5 municípios → "uns 15, acho" → 1h telefone | **Filtro dinâmico**: Órgão + Município + Tipo + Período → número exato, tendência, sentimento, sub-temas |
| 3. Decide onde atuar | "Feeling" ou reclamação de ouvidor amigo | **Alertas automáticos**: 🔴 Pico sentimento neg (Saúde/Feira +300% 48h), 🟡 SLA risco (12 ouvidorias >20% vencendo), 🟢 Tema emergente (Enchente+transporte em 8 municípios) |
| 4. É surpreendido | Quarta: "Por que não avisaram surto Educação/Vitória da Conquista?" | **Alerta tempo real (WhatsApp/e-mail)**: Surto detectado + ação sugerida |
| 5. Visão desejada | "Onde está o fogo, quão grande, há quanto tempo, quem tá apagando" | **Fire View**: Mapa BA + cards 🔴/🟡/🟢 com nº manifs, sentimento, tema top, SLA %, responsável, status ação |
| 6. Confia nos dados | Planilhas erradas (atraso, duplicidade, classificação errada) | **Linha rastreável**: cada número → clica → vê manifs brutas → classificação IA + confirmação humana (✅/🤖) |
| 7. Entrega p/ Ouvidora | PPT às pressas, prints Excel, texto genérico | **Relatório executivo auto-gerado**: Resumo 1-página + ações tomadas + recomendações + exporta PDF/Word 1 clique |

**Critérios de Aceitação UJ-2**:
- AC-UJ2-1: Dashboard carrega heatmap 302 ouvidorias em < 3s; filtros aplicam em < 1s
- AC-UJ2-2: Alertas configuráveis por threshold (ex.: crescimento > 2σ, sentimento < -0.7, SLA > 80% vencendo)
- AC-UJ2-3: Alerta enviado via WhatsApp Business API e e-mail em < 5 min da detecção
- AC-UJ2-4: Fire View mostra mapa BA interativo com drill-down até manifestação individual
- AC-UJ2-5: Relatório executivo gerado em < 30s com template parametrizável

---

### UJ-3: Arany/Andrea — Ouvidora Geral / Adjunta (Visão Estratégica + Prestação Contas)

> **Pior Cenário**: Quarta 14h, reunião extraordinária Governador + Secretário + Controladoria. Matéria jornalística sobre surto denúncias Saúde interior. Pergunta: *"Quantas denúncias de desvio de merenda temos hoje no sertão?"* — **Silêncio.**

| Etapa | Pior Cenário Hoje | Solução MVP |
|-------|-------------------|-------------|
| 1. Prepara reunião estratégica | Mutirão noite anterior → CSV → Excel → PowerPoint → madrugada descobre 30 ouvidorias não batem → apresenta com disclaimer | **Visão Estratégica tempo real**: KPIs oficiais (volume, % prazo, sentimento, top 5 temas/órgãos) + comparativo vs. ano anterior + "Gerar Briefing Governador" → PDF 1-página |
| 2. Responde autoridade | "Estamos apurando..." → 48h força-tarefa → resposta genérica | **Consulta ad-hoc 30s**: Filtro `Tema=Merenda + Tipo=Denúncia + Região=Sertão + 30d` → 47 denúncias, 12 municípios, sentimento -0.85, 3 servidores citados → resposta na hora com números |
| 3. Relatório Art. 15 (anual) | Mar-Abr: equipe para 60 dias → planilhas, cruzamentos manuais, narrativas do zero → risco inconsistência | **Exportador Art. 15 contínuo**: Estrutura fixa pré-preenchida todo dia + narrativa LLM fine-tuned 5 anos relatórios OGE → revisão humana em dias → assinatura digital + publicação portal |
| 4. Gestão crise reputacional | Sexta 18h: vazamento "Ouvidoria ignora assédio hospital X" → Segunda: nota reativa frágil → imprensa cobra números | **Monitoramento ativo**: Alerta "Tema sensível ascensão" — Assédio/Hospital X +400% 72h, sentimento -0.95 → Dossiê automático + nota técnica 1h |
| 5. Decisão política pública | Intuição + pressão política → recursos onde grita mais, não onde dói mais | **Evidência territorial**: Mapa calor BA (12 municípios = 60% denúncias Saúde) + série temporal (transporte rural +18%/trim) + benchmarking anônimo (Ouvidoria A 85%/15d vs B 40%/45d) |
| 6. Auditoria (CGU/MP/TCU) | "Trilha completa denúncia 2024.001.045.891" → 3 dias busca manual TAG + e-mails + ofícios → lacunas no rastro | **Rastro único imutável**: `log TAG → classificação IA v1.2.3 → confirmação Maria (timestamp, hash) → encaminhamento → resposta órgão → resposta cidadão → fechamento` → exportação auditoria 1 clique (JSON/CSV assinado) |
| 7. Legado / Transição | Novo governo: zero memória analítica → 4 anos inteligência perdidos | **Base conhecimento institucional**: Modelos versionados (changelog) + dataset rotulado crescendo (2k → 50k) + relatórios anuais comparáveis + software público (código+pesos abertos) |

**Critérios de Aceitação UJ-3**:
- AC-UJ3-1: Visão Estratégica carrega KPIs em < 2s; "Briefing Governador" gera PDF em < 10s
- AC-UJ3-2: Consulta ad-hoc (filtros livres) retorna resultado em < 5s com paginação
- AC-UJ3-3: Exportador Art. 15 produz documento Word/PDF com todas as seções legais pré-preenchidas; narrativa sugerida editável
- AC-UJ3-4: Alerta tema sensível disparado quando crescimento > 300% em 72h + sentimento < -0.9
- AC-UJ3-5: Rastro de auditoria exportável em < 30s para qualquer manifestação (com anonimização LGPD)

---

### UJ-4: Dr. Roberto — Secretário de Saúde / Gestor de Órgão Fiscalizado

> **Pior Cenário**: Terça 9h. Recebe ofício OGE: *"47 denúncias merenda escolar no sertão — providências em 8 dias"*. Ele **não sabia**. Equipe faz força-tarefa: busca no SEI, liga p/ coordenações regionais, monta planilha. **Quinta 17h**: descobre 3 denúncias são do mesmo município, mesmo padrão — **surto localizado**. Resposta sai **genérica**, prazo estourado. MP cobra: *"Por que não agiram antes?"* — **Sanção administrativa iminente.**

| Etapa | Pior Cenário Hoje | Solução MVP |
|-------|-------------------|-------------|
| 1. Recebe demanda | Ofício físico/e-mail → distribuição manual → perde-se na fila | **Feed automático por órgão**: Webhook TAG → painel "Minhas Demandas" no portal do órgão + e-mail/WhatsApp |
| 2. Entende o problema | Lê ofício → não vê padrão → trata cada uma isolada | **Visão agregada por tema**: "Merenda Escolar — 47 denúncias, 12 municípios, 3 servidores citados, sentimento -0.85, sub-temas: 'falta proteína', 'vencimento', 'desvio'" |
| 3. Prioriza ação | "Tudo é urgente" → equipe dispersa | **Ranking de prioridade**: Município × volume × sentimento × reincidência → foco onde dói mais |
| 4. Monitora resolução | Planilha controle próprio → não sabe se outras ouvidorias têm mesmo tema | **Visão transversal anônima**: "Outros 5 órgãos têm surto merenda — veja como resolveram (benchmark)" |
| 5. Responde no prazo | Força-tarefa final de semana → resposta padronizada fraca | **Sugestão de resposta baseada em precedentes**: "Respostas eficazes para 'falta proteína': compra emergencial + fiscalização in loco (tempo médio resolução: 12 dias)" |
| 6. Presta contas à OGE | Ofício resposta → protocolo manual → OGE não rastreia | **Trilha integrada**: Resposta no TAG → atualiza status automaticamente → OGE vê SLA cumprido em tempo real |
| 7. Prevenção futura | "Passou a crise" → volta rotina → surto repete no próximo ano | **Alerta preventivo**: "Padrão sazonal merenda: pico jan/fev (início ano letivo) — preparar estoque + fiscalização novembro" |

**Critérios de Aceitação UJ-4**:
- AC-UJ4-1: Webhook TAG → painel órgão em < 30s após encaminhamento
- AC-UJ4-2: Visão agregada mostra temas com volume, sentimento, sub-tópicos, servidores citados (LGPD: apenas cargo/setor, não nome)
- AC-UJ4-3: Ranking prioridade ordenável por volume, sentimento, reincidência, SLA risco
- AC-UJ4-4: Benchmarking anônimo mostra top 3 respostas eficazes por tema (sem identificar órgão)
- AC-UJ4-5: Alerta sazonal configurável por tema + período histórico

---

## 3. Requisitos Funcionais (FR)

### 3.1 Pipeline de Classificação na Entrada

| ID | Requisito | Prioridade | Rastreabilidade |
|----|-----------|------------|-----------------|
| FR-01 | O sistema deve classificar automaticamente cada manifestação registrada no TAG em **tipologia** (6 classes: Denúncia, Reclamação, Sugestão, Elogio, Solicitação, Informação) | Must | UJ-1, UJ-2, UJ-3, UJ-4 |
| FR-02 | O sistema deve classificar automaticamente **sentimento** em 3 classes (Negativo, Neutro, Positivo) + **intensidade** (escala 1-5) | Must | UJ-1, UJ-2, UJ-3, UJ-4 |
| FR-03 | O sistema deve extrair **tópicos/temas recorrentes** usando BERTopic adaptado com vocabulário controlado OGE (seed words por domínio: Saúde, Educação, Segurança, Transporte, etc.) | Must | UJ-1, UJ-2, UJ-3, UJ-4 |
| FR-04 | A classificação deve ocorrer em **tempo real** (batch < 5 min após registro no TAG) via API REST de enriquecimento | Must | UJ-1, UJ-2 |
| FR-05 | A API deve retornar: `tipologia`, `confianca_tipologia`, `sentimento`, `intensidade`, `topicos` (array com label + score), `explicacao_shap` (features + valores), `trechos_destaque` (spans de texto) | Must | UJ-1, UJ-4 |
| FR-06 | O analista deve poder **confirmar ou corrigir** a classificação sugerida via botão na interface; feedback deve ser persistido para retreinamento | Must | UJ-1 |
| FR-07 | O sistema deve suportar **reclassificação em lote** (reprocessamento histórico) sob demanda | Should | UJ-3 |

### 3.2 Motor de Alertas e Detecção de Anomalias

| ID | Requisito | Prioridade | Rastreabilidade |
|----|-----------|------------|-----------------|
| FR-08 | O sistema deve detectar **pico de sentimento negativo** por órgão/tema/canal/município (threshold configurável: ex.: crescimento > 2σ em 24h + sentimento médio < -0.7) | Must | UJ-2, UJ-3 |
| FR-09 | O sistema deve detectar **tema emergente** (novo cluster BERTopic ou crescimento acelerado de tópico existente > 300% em 72h) | Must | UJ-2, UJ-3 |
| FR-10 | O sistema deve alertar **risco de SLA** (% manifestações com prazo vencendo em < 48h > threshold por ouvidoria) | Must | UJ-2 |
| FR-11 | Alertas devem ser enviados via **WhatsApp Business API** (template aprovado) e **e-mail** com: título, métrica disparadora, valor atual, threshold, link para drill-down no dashboard | Must | UJ-2, UJ-3 |
| FR-12 | Alertas devem ter **gestão de ciclo de vida**: Aberto → Em investigação → Ação tomada → Fechado (com registro de quem, quando, o que fez) | Should | UJ-2, UJ-4 |

### 3.3 Dashboards

| ID | Requisito | Prioridade | Rastreabilidade |
|----|-----------|------------|-----------------|
| FR-13 | **Dashboard Analista**: Fila priorizada por score risco (sentimento × urgência × SLA), badges visuais, painel lateral com classificação sugerida + explicabilidade + trechos + [Confirmar]/[Corrigir] | Must | UJ-1 |
| FR-14 | **Dashboard Gestor (Coordenador)**: Heatmap 302 ouvidorias × sentimento, top 10 temas, SLA %, filtros dinâmicos (órgão, município, tipo, período, canal), Fire View (mapa BA + cards), drill-down até manifestação | Must | UJ-2 |
| FR-15 | **Visão Estratégica (Ouvidora)**: KPIs oficiais tempo real (volume, % prazo, sentimento rede, top 5 temas/órgãos), comparativo vs. ano anterior, "Gerar Briefing Governador" (PDF 1-página), consulta ad-hoc filtros livres | Must | UJ-3 |
| FR-16 | **Painel Órgão Fiscalizado**: Feed "Minhas Demandas" (webhook TAG), visão agregada por tema (volume, sentimento, sub-tópicos, servidores citados — cargo/setor apenas), ranking prioridade, benchmarking anônimo, alerta sazonal | Must | UJ-4 |

### 3.4 Exportador Relatório Art. 15 (Lei 13.460/2017)

| ID | Requisito | Prioridade | Rastreabilidade |
|----|-----------|------------|-----------------|
| FR-17 | O sistema deve gerar **rascunho estruturado** do Relatório Anual de Gestão com seções obrigatórias: (I) nº manifestações recebidas, (II) motivos/tipologias, (III) análise pontos recorrentes, (IV) providências adotadas | Must | UJ-3 |
| FR-18 | Deve incluir **narrativa sugerida por LLM** fine-tuned em 5 anos de relatórios OGE anteriores, editável pela equipe | Must | UJ-3 |
| FR-19 | Exportação em **Word (.docx), PDF e Excel** com template oficial OGE (cabeçalho, rodapé, numeração, assinatura digital) | Must | UJ-3 |
| FR-20 | Dados devem ser **pré-preenchidos diariamente** (estrutura fixa atualizada) — relatório "vivo", não batch anual | Should | UJ-3 |

### 3.5 Rastro de Auditoria e Conformidade

| ID | Requisito | Prioridade | Rastreabilidade |
|----|-----------|------------|-----------------|
| FR-21 | Cada manifestação deve ter **linha de auditoria imutável**: log TAG original → classificação IA (versão modelo, timestamp, hash) → confirmação/correção analista (user, timestamp, hash) → encaminhamento → resposta órgão → resposta cidadão → fechamento | Must | UJ-3, LGPD, CGU |
| FR-22 | Exportação de auditoria (JSON/CSV assinado digitalmente) para qualquer manifestação ou intervalo em < 30s | Must | UJ-3 |
| FR-23 | Anonimização automática na exportação (LGPD): remoção/nomeação de dados sensíveis (nome, CPF, endereço, dados sigilosos) preservando cargo/setor para contextualização | Must | LGPD, UJ-4 |

---

## 4. Requisitos Não-Funcionais (NFR)

| ID | Requisito | Categoria | Critério de Aceitação |
|----|-----------|-----------|----------------------|
| NFR-01 | **Latência API enriquecimento** | Performance | P95 < 500ms (CPU), P99 < 2s (GPU burst) |
| NFR-02 | **Throughput API** | Performance | ≥ 100 req/s sustentado; burst 500 req/s |
| NFR-03 | **Disponibilidade** | Reliability | 99,5% (excluindo manutenção programada) |
| NFR-04 | **Tempo carregamento dashboards** | Performance | Heatmap 302 ouvidorias < 3s; Fila analista 100+ itens < 2s; Consulta ad-hoc < 5s |
| NFR-05 | **Deploy soberano** | Security/Compliance | 100% on-prem OpenShift Gov.br; zero tráfego internet pública para dados/treino |
| NFR-06 | **LGPD — Base legal** | Compliance | Execução de política pública (Art. 7º III LGPD); DPIA documentado; DPO OGE sign-off |
| NFR-07 | **Sigilo/Anonimato manifestações** | Compliance | Cartilha §10: dados anonimizados antes de vetorização; logs sem texto bruto; acesso restrito por papel |
| NFR-08 | **Explicabilidade decisões** | Compliance/Trust | SHAP values + regras léxicas para 100% classificações; auditável por CGU/MP |
| NFR-09 | **Rastreabilidade modelo** | Governance | MLflow registry: versão semântica, lineage dados→treino→validação→deploy, changelog |
| NFR-10 | **Drift detection** | Operations | PSI embeddings < 0.1; KS-test scores < 0.05; alerta automático + retreino mensal se violado |
| NFR-11 | **Validação humana contínua** | Quality | Painel 5 analistas sêniores valida n=100/semana; taxa "confirmar" ≥ 85%; F1 staging ≥ 0.88 p/ promoção prod |
| NFR-12 | **Integração TAG** | Integration | Adapter pattern (banco → Kafka → plataforma); contrato OpenAPI versionado; fallback CSV diário |
| NFR-13 | **Observabilidade** | Operations | Prometheus/Grafana (métricas), Loki (logs), Tempo (traces); SLOs definidos e alertas |
| NFR-14 | **Acessibilidade** | Usability | WCAG 2.1 AA; suporte leitor tela; navegação teclado; contraste adequado |
| NFR-15 | **Idioma** | Localization | PT-BR (vocabulário administrativo baiano); suporte a regionalismos em dicionário customizado |

---

## 5. Requisitos de Dados

### 5.1 Entrada (TAG → Plataforma)

| Campo | Tipo | Obrigatório | Observação |
|-------|------|-------------|------------|
| `id_manifestacao` | UUID | Sim | Chave primária TAG |
| `texto_manifesto` | Text | Sim | Corpo da manifestação (anonimizado no processamento) |
| `tipologia_declarada` | Enum[6] | Não | Tipologia informada pelo cidadão (pode estar errada) |
| `canal` | Enum[7] | Sim | Site, 0800, WhatsApp, Facebook, Instagram, E-mail, Presencial, ba.gov.br |
| `orgao_destino` | String | Sim | Órgão encaminhado (código SIORG) |
| `municipio` | String | Não | IBGE 7 dígitos |
| `data_registro` | DateTime | Sim | ISO 8601 |
| `anexos` | Array[Object] | Não | Metadados: tipo, tamanho, hash (arquivos no storage TAG) |
| `dados_cidadao` | Object | Sim (parcial) | Nome, CPF (hash), endereço (hash) — **apenas para anonimização**, não persistido |

### 5.2 Saída (Plataforma → TAG)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `tipologia_sugerida` | Enum[6] | Classificação IA |
| `confianca_tipologia` | Float [0,1] | Probabilidade classe predita |
| `sentimento` | Enum[3] | Negativo / Neutro / Positivo |
| `intensidade` | Int [1,5] | Escala ordinal |
| `topicos` | Array[Object] | `{label, score, nivel}` — ex.: `{"label": "Saúde - Falta medicamento", "score": 0.92, "nivel": 2}` |
| `explicacao_shap` | Object | Features + valores SHAP por classe |
| `trechos_destaque` | Array[Object] | `{inicio, fim, label, score}` — spans de texto |
| `versao_modelo` | String | SemVer (ex.: v1.2.3) |
| `timestamp_processamento` | DateTime | ISO 8601 |

### 5.3 Anonimização (Pré-Processamento)

- **NER Português** (spaCy pt_core_news_lg + regras OGE): detecta PESSOA, CPF, ENDEREÇO, ORG, DATA, TELEFONE, EMAIL, PROCESSO_SEI, MATRICULA
- **Substituição determinística**: `[NOME_1]`, `[CPF_1]`, `[ENDERECO_1]`, `[ORGAO_1]` — mantém co-referência interna
- **Lista de exclusão**: termos jurídico-administrativos baianos que NÃO devem ser anonimizados (ex.: "OGE", "TAG", "SECOM", "SAEB", "SIAFEM", "SAC", "Roteiro", "Posta de saúde")
- **Zero logs de texto bruto** — apenas hashes e metadados

### 5.4 Retenção e Exclusão

| Dado | Retenção | Base Legal |
|------|----------|------------|
| Manifestações enriquecidas (TAG) | Conforme TAG (política órgão) | Lei 13.460, LAI |
| Feedback analista (confirmar/corrigir) | 5 anos | Auditoria modelo |
| Logs API / métricas | 2 anos | Observabilidade |
| Modelos versionados (MLflow) | Indeterminado | Patrimônio intelectual público |
| Exportações auditoria | Conforme solicitação | CGU/MP/TCU |

---

## 6. Contratos de Integração

### 6.1 API Enriquecimento (TAG → Plataforma)

```
POST /api/v1/enriquecer
Content-Type: application/json
Authorization: Bearer <service-token>

Request:
{
  "manifestacoes": [
    {
      "id": "uuid",
      "texto": "string (anonimizado)",
      "metadados": { "canal": "site", "orgao": "SESAB", "municipio": "2910800" }
    }
  ]
}

Response (200):
{
  "resultados": [
    {
      "id": "uuid",
      "tipologia": "DENUNCIA",
      "confianca_tipologia": 0.94,
      "sentimento": "NEGATIVO",
      "intensidade": 4,
      "topicos": [
        {"label": "Saúde - Falta medicamento", "score": 0.91, "nivel": 2}
      ],
      "explicacao_shap": {"features": {...}},
      "trechos_destaque": [{"inicio": 45, "fim": 67, "label": "falta medicamento", "score": 0.98}],
      "versao_modelo": "v1.2.3",
      "timestamp": "2026-07-15T10:30:00Z"
    }
  ]
}
```

- **SLA**: P95 < 500ms; disponibilidade 99.5%
- **Autenticação**: mTLS + token serviço (rotacionado 30d)
- **Versionamento**: `/v1/`, `/v2/` — retrocompatibilidade 12 meses

### 6.2 Webhook TAG → Órgão Fiscalizado (UJ-4)

```
POST /webhook/tag/encaminhamento
Content-Type: application/json
X-TAG-Signature: sha256=<hmac>

Payload:
{
  "evento": "MANIFESTACAO_ENCAMINHADA",
  "manifestacao_id": "uuid",
  "orgao_destino_codigo": "2900101",
  "tipologia": "DENUNCIA",
  "tema_principal": "Saúde - Falta medicamento",
  "sentimento": "NEGATIVO",
  "intensidade": 4,
  "prazo_resposta_dias": 8,
  "link_tag": "https://tag.ouvidoria.ba.gov.br/manifestacao/uuid"
}
```

### 6.3 Alertas (Saída)

- **WhatsApp Business API**: Template `alerta_ouvidoria_v1` (aprovado Meta)
- **E-mail**: Template HTML + texto plano, anexo CSV opcional
- **Formato comum**:
```json
{
  "alerta_id": "uuid",
  "tipo": "PICO_SENTIMENTO_NEGATIVO",
  "severidade": "CRITICA",
  "metricas": {"crescimento_pct": 350, "sentimento_medio": -0.82, "volume_24h": 47},
  "dimensoes": {"orgao": "SESAB", "municipio": "2910800", "tema": "Merenda escolar"},
  "link_dashboard": "https://oge-insight.gov.br/alertas/uuid",
  "timestamp": "2026-07-15T10:30:00Z"
}
```

---

## 7. Segurança, Privacidade e Conformidade

| Requisito | Implementação | Validação |
|-----------|---------------|-----------|
| **LGPD — Base legal** | Art. 7º III (execução política pública) + Art. 11 (dados sensíveis) | DPIA aprovado DPO OGE + PGE |
| **Sigilo manifestações (Cartilha §10)** | Anonimização NER + substituição ANTES de qualquer vetorização; dados sigilosos nunca entram no modelo | Teste penetração + revisão código |
| **Anonimato manifestações** | Hash irreversível CPF/nome; co-referência apenas interna ao processamento | Auditoria logs |
| **Controle de acesso** | RBAC: Analista (leitura+feedback), Coordenador (dashboards+alertas), Ouvidora (visão estratégica+exportação), Admin (modelo+infra), Órgão (feed próprio) | Matriz acessos revisada trimestral |
| **Criptografia** | Em trânsito: mTLS 1.3; Em repouso: AES-256 (storage Gov.br) | Certificados ICP-Brasil |
| **Auditoria de ações** | Log imutável (append-only) em Loki + assinatura digital periódica | Exportação auditoria 1 clique |
| **Conformidade Gov.br** | Deploy OpenShift Gov.br; imagens registry interno (Harbor); políticas rede Zero Trust | Homologação SEPLAN/SAEB |
| **Segurança modelo** | Model signing (cosign); verificação assinatura no deploy; scan vulnerabilidades (Trivy) | Pipeline CI/CD bloqueia se falhar |

---

## 8. Premissas, Restrições e Dependências

### Premissas (Assumptions)

| ID | Premissa | Risco se Falsa | Validação |
|----|----------|----------------|-----------|
| A-01 | TAG expõe API REST ou permite acesso direto ao banco (PostgreSQL/Oracle) para leitura/escrita | Integração vira batch CSV diário (latência 24h) | Spike técnico Semana 1 |
| A-02 | Corpus histórico ≥ 15.000 manifestações rotuladas (tipologia + resposta final) nos últimos 3 anos | Necessário rotulagem ativa massiva (custo/tempo) | Auditoria corpus Fase 0 |
| A-03 | Kappa inter-analistas ≥ 0.75 por tipologia (consistência rótulos) | Modelo aprende ruído; teto acurácia baixo | Cálculo kappa Fase 0 |
| A-04 | OpenShift Gov.br provisionado com quota GPU (1x A100 40GB ou 2x A100 24GB) | Treino em CPU → 10x mais lento; inviabiliza iteração | Confirmação SAEB/SEPLAN |
| A-05 | 3-5 analistas sêniores disponíveis 4h/semana para validação contínua | Sem human-in-the-loop → drift não detectado | Compromisso Coord. Rede |
| A-06 | Hugging Face Hub acessível OU registry interno com BERTimbau-large pré-baixado | Não consegue baixar modelo base | Teste conectividade Semana 1 |
| A-07 | Orçamento infra Gov.br aprovado (R$ 150-300k/6 meses) | Projeto para ou escopo reduzido | Confirmação SEPLAN |

### Restrições (Constraints)

| ID | Restrição | Origem |
|----|-----------|--------|
| C-01 | Deploy 100% on-prem OpenShift Gov.br — zero nuvem pública/comercial | LGPD, Decreto 10.046, Política Gov.br |
| C-02 | Dados de manifestações **nunca** saem do perímetro Estadual | Sigilo (Cartilha §10), LGPD Art. 11 |
| C-03 | Modelo deve ser **explicável** (SHAP + regras) para auditoria CGU/MP/TCU | Lei 13.460, Princípio transparência |
| C-04 | Integração TAG via **contrato oficial** (API/DB) — sem "gambiarras" | Governança TI Estadual |
| C-05 | Vocabulário deve cobrir **jargão administrativo baiano** (leis, decretos, gírias regionais) | Qualidade classificação |
| C-06 | Relatório Art. 15 deve seguir **estrutura legal exata** (Art. 15 incisos I-IV) | Lei 13.460/2017 |

### Dependências Externas

| ID | Dependência | Responsável | Prazo Necessário |
|----|-------------|-------------|------------------|
| D-01 | Acesso TAG (API/DB + documentação + sandbox) | SAEB / Coord. TI OGE | Semana 1 |
| D-02 | Provisionamento OpenShift Gov.br (namespace, GPU quota, registry, MLflow, Airflow) | SAEB / SEPLAN | Semana 2 |
| D-03 | WhatsApp Business API (conta verificada, templates aprovados) | SECOM / OGE | Semana 3 |
| D-04 | Certificados mTLS / ICP-Brasil para APIs | SAEB / PGE | Semana 2 |
| D-05 | DPO OGE sign-off DPIA | DPO OGE / PGE | Semana 4 |
| D-06 | Assessoria Jurídica validação template Art. 15 + narrativa LLM | Assessoria Jurídica OGE | Semana 6 |

---

## 9. Critérios de Aceitação Globais (Definition of Done - MVP)

| Critério | Métrica | Como Verificar |
|----------|---------|----------------|
| **Classificação funcional** | F1 macro tipologia ≥ 0.90; F1 macro sentimento ≥ 0.85 | Teste holdout 20% + validação painel 5 analistas (n=200) |
| **Latência API** | P95 < 500ms (CPU) | Load test k6 (100 req/s sustentado, 30 min) |
| **Dashboards carregam** | Analista < 2s; Gestor < 3s; Estratégica < 2s | Lighthouse CI + testes manuais |
| **Alertas disparam** | 100% cenários configurados detectados em < 1h | Simulação injetada + verificação logs |
| **Exportador Art. 15** | Documento Word/PDF com todas seções legais pré-preenchidas; narrativa editável | Revisão Assessoria Jurídica + Ouvidora |
| **Rastro auditoria** | Exportação JSON/CSV assinado < 30s para qualquer manifestação | Teste auditoria simulada (CGU/MP) |
| **LGPD/Sigilo** | Zero texto bruto em logs; anonimização 100% antes de vetorização; DPIA aprovado | Auditoria segurança + DPO sign-off |
| **Deploy Gov.br** | Pipeline CI/CD passa; imagem assinada; roda em homolog + prod | Pipeline logs + assinatura cosign |
| **Observabilidade** | Dashboards Prometheus/Grafana ativos; alertas SLO configurados; Loki/Tempo coletando | Smoke test produção |
| **Adoção** | ≥ 60% analistas ativos/dia (login + ação no dashboard) | Métrica analytics 30 dias pós-deploy |

---

## 10. Roadmap Pós-MVP (v1.1+)

| Fase | Entrega | Estimativa | Dependência |
|------|---------|------------|-------------|
| v1.1 | Classificação urgência/risco (risco vida, corrupção) | +3 meses | Rotulagem especializada (Corregedoria/MP) |
| v1.1 | Análise de providências (NLP respostas órgãos) | +4 meses | Corpus respostas históricas estruturado |
| v1.2 | Classificação hierárquica temas (taxonomia OGE oficial) | +2 meses | Taxonomia aprovada Coord. Rede |
| v1.2 | Benchmarking anônimo inter-ouvidorias (painel público) | +3 meses | Acordo cooperação CGU/Consórcio Nordeste |
| v1.3 | Painel transparência cidadã (dados agregados anonimizados) | +4 meses | Aprovação Ouvidora + CGU |
| v1.3 | Integração SEI / e-SIC (cruzamento LAI) | +3 meses | API SEI / e-SIC disponível |

---

## 11. Riscos Críticos e Mitigações (Resumo)

| Risco | Prob. | Impacto | Mitigação Principal |
|-------|-------|---------|---------------------|
| Corpus ruidoso / kappa baixo | Alta | Alto | Fase 0 obrigatória: auditoria + gold set n=2.000 com 3 analistas sêniores |
| Resistência cultural analistas | Média | Alto | Posicionamento "copiloto"; gamificação acurácia; quick wins alertas óbvios |
| LGPD / vazamento treino | Baixa | Crítico | Treino 100% on-prem; anonimização ANTES de vetorização; zero logs texto bruto |
| Drift linguagem (enchentes, gírias, políticas) | Média | Médio | Retreino mensal automático + PSI/KS monitoring + validação humana |
| TAG legada instável / sem API | Média | Alto | Spike Semana 1; adapter pattern; fallback CSV; contrato versionado |
| Viés sub-representação (municípios pequenos, temas raros) | Média | Médio | Métricas por subgrupo obrigatórias; oversampling + threshold adaptativo |

---

## 12. Aprovações

| Papel | Nome | Assinatura | Data |
|-------|------|------------|------|
| Product Owner (OGE) | | | |
| Coord. TI / Arquitetura (SAEB) | | | |
| DPO / Jurídico (PGE) | | | |
| Ouvidora Geral | Arany Santana | | |
| Ouvidora Adjunta | Andrea Montenegro | | |
| Coord. Rede Ouvidorias | Viviane Pereira | | |

---

*PRD versão 1.0 — 2026-07-15 — Baseado em Product Brief (`../briefs/brief-bmad-2026-07-15/brief.md`) e Addendum (`../briefs/brief-bmad-2026-07-15/addendum.md`). User Journeys validadas: UJ-1 (Maria/Analista), UJ-2 (Carlos/Coordenador), UJ-3 (Arany/Ouvidora), UJ-4 (Dr. Roberto/Gestor Órgão).*