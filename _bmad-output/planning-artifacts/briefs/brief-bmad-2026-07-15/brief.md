---
title: "Product Brief: Plataforma de Análise de Sentimento e Temas para a Ouvidoria Geral do Estado da Bahia"
status: draft
created: "2026-07-15"
updated: "2026-07-15"
project: "bmad"
author: "Bruno"
intent: "create"
---

# Product Brief: Plataforma de Análise de Sentimento e Temas para a Ouvidoria Geral do Estado da Bahia

## Executive Summary

A Ouvidoria Geral do Estado da Bahia (OGE) coordena uma rede de **302 ouvidorias especializadas** interligadas pelo sistema **TAG** (Sistema de Ouvidoria e Gestão Pública), recebendo milhares de manifestações anuais — denúncias, reclamações, sugestões, elogios, solicitações e pedidos de informação — de cidadãos baianos e servidores públicos. Hoje, cada manifestação é lida e classificada manualmente por analistas humanos, o que cria um gargalo de escala: **não é possível detectar padrões de sentimento, temas emergentes ou picos de insatisfação em tempo hábil para ação preventiva**.

Este produto é uma **plataforma de análise de sentimento e modelagem de tópicos (topic modeling) integrada ao TAG**, que classifica automaticamente cada manifestação na entrada (tipologia Lei 13.460/2017 + sentimento + temas recorrentes), gera dashboards operacionais para analistas e gestores, alertas de anomalias (picos de sentimento negativo por órgão/tema) e insumos automatizados para o **Relatório Anual de Gestão (Art. 15, Lei 13.460/2017)** — motivos, pontos recorrentes, providências.

O diferencial não é "IA genérica", mas **modelagem adaptada à linguagem administrativa/jurídica baiana, explicabilidade para auditoria (LGPD/Lei 13.460), integração nativa ao TAG (on-prem ou nuvem soberana) e geração direta dos artefatos de prestação de contas exigidos por lei**.

---

## The Problem

| Dor | Evidência (Cartilha OGE / Lei 13.460) | Impacto Hoje |
|-----|----------------------------------------|--------------|
| **Volume vs. capacidade humana** | 302 ouvidorias especializadas + OGE central; milhares de manifestações/ano (Art. 15: "número de manifestações recebidas no ano anterior") | Leitura 1-a-1 consome 100% do tempo de analistas; zero tempo para análise estratégica |
| **Cegueira a padrões** | Art. 15 inc. III: "análise dos pontos recorrentes" — hoje feito manualmente no relatório anual | Temas emergentes (ex.: surto de denúncias em saúde num município) só aparecem *post mortem* no relatório anual |
| **Triagem inconsistente** | Tipologias: denúncia, reclamação, sugestão, elogio, solicitação, informação (Cartilha §6) | Classificação manual varia entre analistas/ouvidorias; viés de classificação compromete indicadores |
| **Sentimento invisível** | Art. 6º inc. VI: "identificar e interpretar o grau de satisfação do cidadão" | Hoje só capturado em pesquisas pontuais; não há termômetro contínuo por órgão/tema/canal |
| **Relatório anual artesanal** | Art. 15: motivos, pontos recorrentes, providências — consolidados manualmente | Meses de trabalho analítico; dados já defasados quando publicados |
| **LGPD / Sigilo / Anonimato** | Cartilha §10: "Manifestações Anônimas e Sigilosas" | Qualquer solução de IA deve rodar em ambiente controlado (on-prem / nuvem soberana), com explicabilidade e rastreabilidade de decisão |

---

## The Solution

**Plataforma OGE-Insight** — módulo analítico acoplado ao TAG (via API/banco/ETL) que executa três pipelines contínuos:

| Pipeline | Entrada | Saída | Frequência |
|----------|---------|-------|------------|
| **Classificação na Entrada** | Texto bruto da manifestação (registro no TAG) | Tipologia (6 classes Lei 13.460) + Sentimento (neg/neutro/pos + intensidade) + Tópicos (LDA/BERTopic adaptado vocabulário admin BA) | Tempo real (batch < 5 min) |
| **Detecção de Anomalias** | Série temporal de sentimento/tópico por órgão/canal/município | Alertas: pico de sentimento negativo, tema emergente, desvio de padrão histórico | Diário / tempo real configurável |
| **Relatório Automatizado (Art. 15)** | Agregados anuais por tipologia, sentimento, tópico, órgão, providência | Rascunho estruturado do Relatório de Gestão: tabelas de volume, ranking de temas recorrentes, evolução temporal, gap de providências | Sob demanda / agendado anual |

**Entregáveis operacionais:**
- **Dashboard Analista** (fila priorizada por sentimento negativo + urgência temática, explicação da classificação)
- **Dashboard Gestor/Ouvidor** (visão executiva: heatmap órgão × sentimento, top temas emergentes, alertas)
- **API de Enriquecimento** (TAG chama → retorna `tipologia`, `sentimento`, `topicos`, `explicacao_shap`)
- **Exportador Art. 15** (Word/PDF/Excel com seções pré-preenchidas + narrativa sugerida por LLM fine-tuned em relatórios anteriores)

---

## What Makes This Different

| Diferencial | Por que importa para OGE/BA |
|-------------|-----------------------------|
| **Vocabulário administrativo baiano** | Modelos genéricos falham em "posta de saúde", "SAC", "roteiro", "matrícula", "SIAFEM", gírias regionais; fine-tuning em corpus histórico do TAG |
| **Explicabilidade nativa (SHAP/LIME + regras)** | Auditoria LGPD/Lei 13.460 exige justificar: "por que classificou como denúncia + sentimento negativo?" |
| **Deploy on-prem / Cloud Gov.br** | Dados sensíveis (denúncias, sigilo, anonimato) não saem do perímetro de segurança do Estado |
| **Integração TAG nativa** | Não é "mais um dashboard"; enriquece o registro no momento da criação — analista já recebe classificado |
| **Geração de relatório legal (Art. 15)** | Transforma obrigação burocrática de meses em horas; garante consistência histórica |
| **Governança de modelo** | Versionamento, validação periódica com analistas humanos (human-in-the-loop), drift detection |

---

## Who This Serves

| Persona | Papel | Necessidade Crítica | Como a Plataforma Atende |
|---------|-------|---------------------|---------------------------|
| **Analista de Ouvidoria (OGE / Especializadas)** | Triagem, classificação, resposta | Reduzir tempo de leitura; priorizar graves; consistência | Fila ranqueada por risco (sentimento + tema); sugestão de classificação com explicação; atalho "confirmar/corrigir" retroalimenta modelo |
| **Coordenador da Rede (OGE)** | Gestão da rede de 302 ouvidorias; qualidade do dado | Visão transversal; padronização; cobrar prazos | Heatmap rede × sentimento; ranking de não-conformidade de classificação; alertas de SLA |
| **Ouvidor(a) Geral / Adjunta** | Decisão estratégica; prestação de contas | Detecção precoce de crises; relatório anual (Art. 15) | Alertas executivos (WhatsApp/e-mail); relatório Art. 15 semi-automatizado |
| **Gestores de Órgãos Fiscalizados** | Receber demandas; dar providências | Saber *o que* está pegando fogo *agora* | Feed de temas emergentes por órgão; benchmarking anônimo entre pares |
| **Cidadão / Usuário Final** | — | Resposta mais rápida e assertiva | Efeito indireto: triagem ágil → resposta no prazo (Art. 11: prazo de resposta) |

---

## Success Criteria

| Métrica | Baseline (Estimado) | Meta 6 meses | Meta 12 meses | Fonte |
|---------|---------------------|--------------|---------------|-------|
| **% manifestações classificadas automaticamente na entrada** | 0% (100% manual) | ≥ 80% com confiança > 0,85 | ≥ 95% | TAG / API logs |
| **Acurácia tipologia (vs. analista sênior gold standard)** | N/A | ≥ 90% F1 macro | ≥ 94% F1 macro | Validação amostral mensal (n=200) |
| **Acurácia sentimento (3 classes)** | N/A | ≥ 85% F1 macro | ≥ 90% F1 macro | Idem |
| **Tempo médio de triagem por analista** | ~15 min/manif. | ≤ 5 min/manif. (confirmação) | ≤ 3 min/manif. | TAG timestamps |
| **Antecipação de temas emergentes (dias antes do pico)** | 0 (reativo) | ≥ 7 dias | ≥ 14 dias | Comparação alerta vs. pico real |
| **Tempo para gerar relatório Art. 15** | ~60 dias-homem | ≤ 5 dias-homem | ≤ 2 dias-homem | Relatório de projeto |
| **Adoção ativa (analistas usando dashboard/dia)** | 0% | ≥ 60% da força | ≥ 90% | Logins ativos / total |

---

## Scope

### In (v1.0 — 6 meses)

- [ ] Pipeline de classificação tipologia (6 classes Lei 13.460) + sentimento (3 classes + intensidade) + tópicos (BERTopic + vocabulário controlado OGE)
- [ ] API REST de enriquecimento (TAG → plataforma → TAG) com latência < 2s p95
- [ ] Dashboard Analista (fila priorizada, explicação SHAP, botão confirmar/corriger → feedback loop)
- [ ] Dashboard Gestor (heatmap, alertas, top temas, export CSV)
- [ ] Motor de alertas: pico sentimento negativo por órgão/tema/canal; tema emergente (crescimento > 2σ)
- [ ] Exportador Relatório Art. 15 (estrutura fixa: volume, motivos, pontos recorrentes, providências + narrativa sugerida por LLM fine-tuned)
- [ ] Deploy on-prem (Kubernetes OpenShift Gov.br) + pipeline CI/CD + testes de regressão de modelo
- [ ] Governança: versionamento de modelo, validação mensal com painel de 5 analistas sêniores, drift detection (PSI/KS)

### Out (v1.0)

- Classificação de *urgência/risco* (ex.: risco de vida, corrupção) — requer rotulagem especializada posterior
- Análise de *providências* (NLP sobre texto de resposta do órgão) — v1.1
- Integração com canais externos (WhatsApp, 156, portal) — já alimentam TAG; fora do escopo
- Chatbot para cidadão — fora do escopo (produto distinto)
- Modelagem preditiva de reincidência de manifestante — LGPD sensível; avaliar后

### Future (v1.1+)

- Classificação hierárquica de temas (taxonomia OGE oficial)
- Benchmarking anonimizado entre ouvidorias especializadas
- Painel público de transparência (dados agregados, anonimizados)
- Integração com SEI / e-SIC para cruzamento de pedidos de informação

---

## Vision (2–3 Years)

A **OGE-Insight** torna-se o **cérebro analítico da Rede de Ouvidorias da Bahia** — cada manifestação entra no TAG e sai enriquecida, cada analista triage com superpoderes, cada gestor vê o termômetro da cidadania em tempo real, cada relatório anual nasce de dados vivos, não de planilhas mortas.

A rede de 302 ouvidorias deixa de ser "quem digita no sistema" e passa a ser **rede de inteligência distribuída**: analistas validam, corrigem, ensinam o modelo; o modelo devolve padrões que nenhum humano veria sozinho. A Bahia vira referência nacional (CGU, Ouvidorias Estaduais, TCU) em **ouvidoria baseada em evidência**, com modelo aberto (código + pesos) para adoção por outros entes federados — **software público, para o público**.

---

## Key Risks & Mitigations

| Risco | Prob. | Impacto | Mitigação |
|-------|-------|---------|-----------|
| **Qualidade do corpus histórico (ruído, rótulos inconsistentes)** | Alta | Alto | Fase 0: auditoria + limpeza + rotulagem ativa com 3 analistas sêniores (n=2.000 gold set) antes de treinar |
| **Resistência cultural ("IA vai me substituir")** | Média | Alto | Posicionar como "copiloto"; analista valida → ganha tempo; gamificação de acurácia; quick wins visíveis |
| **LGPD / Sigilo / Dados sensíveis vazarem em treino** | Baixa | Crítico | Treino 100% on-prem; dados anonimizados (NER + substituição) antes de qualquer vetorização; sem logs de texto bruto |
| **Drift de linguagem (novos gírias, novas políticas, pandemia, enchentes)** | Média | Médio | Retreinamento mensal automático + validação humana; monitoramento PSI/KS em produção |
| **Integração TAG legada (banco/versão/API instável)** | Média | Alto | Spike técnico Semana 1; adapter pattern; contrato de interface versionado; fallback manual |
| **Viés de modelo (sub-representação de municípios pequenos, temas raros)** | Média | Médio | Métricas por subgrupo (órgão, região, canal); oversampling + threshold adaptativo por classe rara |

---

## Open Questions (para resolver no Discovery detalhado)

1. **Acesso ao TAG:** API REST? Acesso direto ao banco (PostgreSQL/Oracle)? Exportação batch (Parquet/CSV)? Quem é o dono técnico?
2. **Corpus histórico:** Quantas manifestações rotuladas (tipologia + resposta) existem nos últimos 3 anos? Qual a taxa de concordância entre analistas (kappa)?
3. **Infra alvo:** OpenShift Gov.br já provisionado? GPUs disponíveis (A100/T4)? Políticas de modelo (Hugging Face Hub bloqueado?).
4. **Equipe OGE dedicada:** Quantos analistas podem dedicar 4h/semana para validação/rotulagem ativa?
5. **Critério de "sucesso" para Art. 15:** O rascunho gerado precisa ser assinado pelo Ouvidor? Qual o fluxo de aprovação atual?
6. **Métricas de sentimento:** 3 classes (neg/neu/pos) basta ou precisa de granularidade (raiva, frustração, confiança, gratidão)?
7. **Orçamento / contratação:** Desenvolvimento interno (SECOM/SEPLAN/SAEB) ou contratação de fábrica de software? Prazo contratual?

---

## Appendix: Referências Normativas

- **Lei Federal 13.460/2017** (Arts. 6, 13, 14, 15) — Participação, proteção e defesa do usuário; competências; relatório de ouvidoria; relatório de gestão
- **Lei Estadual 12.618/2012** (LAI/BA) — Transparência pública
- **Decreto Estadual 16.283/2015** (Art. 12) — Competências da OGE
- **Cartilha da Ouvidoria (2ª ed., OGE/BA)** — Tipologias, fluxograma, canais, prazos, anonimato, relatórios
- **LGPD (Lei 13.709/2018)** — Base legal: execução de política pública (Art. 7º, III); anonimização; direitos do titular
- **TAG (Sistema de Ouvidoria e Gestão Pública)** — Sistema oficial da rede; homenagem a Tomaz Antônio Gonzaga