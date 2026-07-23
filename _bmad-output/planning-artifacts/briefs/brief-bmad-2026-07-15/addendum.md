---
title: "Addendum: Plataforma de Análise de Sentimento e Temas para OGE-BA"
status: draft
created: "2026-07-15"
updated: "2026-07-15"
parent_brief: "brief-bmad-2026-07-15/brief.md"
---

# Addendum: Plataforma OGE-Insight — Detalhes Técnicos, Decisões e Contexto

> Este documento complementa o **Product Brief** (`brief.md`). Aqui ficam detalhes que não cabem no brief executivo (1–2 páginas) mas são essenciais para PRD, arquitetura e contratação.

---

## 1. Open Questions Detalhadas (para Discovery com Stakeholders OGE)

| # | Pergunta | Por que importa | Quem responde | Critério de "pronto" |
|---|----------|-----------------|---------------|----------------------|
| 1 | **Acesso ao TAG:** API REST documentada? Acesso direto ao banco (PostgreSQL/Oracle)? Exportação batch (Parquet/CSV)? Quem é o dono técnico (SAEB/SECOM)? | Define arquitetura de integração (push vs. pull), latência, segurança, contrato de interface | Coord. TI OGE / SAEB | Documento de API / schema banco + sandbox de teste |
| 2 | **Corpus histórico rotulado:** Quantas manifestações com tipologia + resposta final nos últimos 3 anos? Taxa de concordância entre analistas (Cohen's kappa) por tipologia? | Tamanho do dataset de treino; necessidade de rotulagem ativa; baseline de acurácia humana | Analistas OGE + Coord. Rede | Número total + kappa por classe (meta: kappa ≥ 0,75) |
| 3 | **Infra Gov.br:** OpenShift já provisionado? GPUs disponíveis (A100/T4/V100)? Quota de CPU/RAM? Hugging Face Hub acessível ou só registry interno? Políticas de modelo (aprovado/negado)? | Define viabilidade de fine-tuning BERT/bertimbau, batch size, tempo de treino, custo | SAEB / SEPLAN / Provedor Cloud Gov.br | Ficha de capacidade + lista modelos permitidos |
| 4 | **Equipe validação (human-in-the-loop):** Quantos analistas sêniores podem dedicar 4h/semana? Disponibilidade para rotulagem ativa Fase 0 (n=2.000)? | Garante gold set, validação mensal, feedback loop contínuo | Coord. Rede OGE / Ouvidor Adjunta | Lista de nomes + carga horária comprometida |
| 5 | **Critério Art. 15:** O rascunho gerado precisa assinatura do Ouvidor? Fluxo de aprovação atual (quem revisa, quem publica, prazo)? | Define UX do exportador: rascunho → revisão → assinatura → publicação | Ouvidor Geral / Adjunta / Assessoria Jurídica | Fluxo documentado + modelo atual do relatório |
| 6 | **Granularidade sentimento:** 3 classes (neg/neu/pos) + intensidade basta? Ou precisa emoções (raiva, frustração, confiança, gratidão) para relatórios setoriais? | Afeta arquitetura do modelo (multi-label vs. single-label), dataset, avaliação | Coord. Rede / Analistas sêniores | Decisão documentada + casos de uso por emoção |
| 7 | **Orçamento/contratação:** Desenvolvimento interno (equipe SECOM/OGE/SAEB) ou contratação fábrica (edital/termo de referência)? Prazo contratual? Verba alocada? | Define governance, propriedade intelectual, cronograma real | SECOM / SEPLAN / OGE | Termo de referência ou plano interno aprovado |

---

## 2. Riscos — Contexto Técnico Expandido

| Risco | Detalhamento Técnico | Métrica de Monitoramento | Plano B |
|-------|---------------------|--------------------------|---------|
| **Corpus ruidoso / rótulos inconsistentes** | Tipologias confundidas (denúncia vs. reclamação vs. solicitação); analistas juniores rotulam diferente de sêniores; mudança de critério ao longo dos anos | Cohen's kappa por tipologia (meta ≥ 0,75); taxa de discordância em amostra n=200/mês | Fase 0 obrigatória: auditoria + limpeza + rotulagem ativa com 3 analistas sêniores (n=2.000 gold set) antes de treinar; regras de reclassificação automática baseadas em palavras-chave jurídicas |
| **Resistência cultural** | "IA substitui analista"; medo de erro automatizado; perda de autonomia; sindicato | % analistas ativos no dashboard; NPS interno trimestral; taxa de "confirmar" vs. "corrigir" | Posicionamento "copiloto"; analista valida → ganha tempo; gamificação (ranking acurácia); quick wins: alertas de pico óbvios (ex.: enchente → pico denúncias saúde) |
| **LGPD / Sigilo / Vazamento em treino** | Denúncias têm dados sensíveis (nomes, CPF, endereço, conduta funcional); anonimato legal (Cartilha §10); base legal: execução política pública (Art. 7º III LGPD) | Zero logs de texto bruto em stdout/stderr; auditoria de acesso a banco de treino; relatório DPIA | Treino 100% on-prem Gov.br; anonimização NER+substituição ANTES de vetorização (spaCy PT + regras OGE); registry de modelos isolado; sem telemetria externa |
| **Drift de linguagem** | Novas gírias (ex.: "bora", "vapo"), novas políticas (novo programa social), eventos extremos (enchentes 2024, pandemia), mudança de governo | PSI (Population Stability Index) por feature textual; KS-test em embeddings; acurácia em janela deslizante 30d | Retreinamento mensal automático (se PSI > 0,2 ou acurácia cai > 3pp); validação humana amostral (n=100) antes de promover; model registry versionado (MLflow) |
| **Integração TAG legada** | TAG pode ser Oracle Forms / Delphi / Java legacy; API inexistente ou instável; dono técnico indisponível; schema não documentado | Latência P95 API; taxa erro 5xx; disponibilidade TAG | Spike técnico Semana 1 (acesso, schema, API); adapter pattern (banco → Kafka → plataforma); fallback manual (export CSV diário + upload); contrato de interface versionado (OpenAPI) |
| **Viés de modelo (sub-representação)** | Municípios pequenos (< 50k hab) têm poucas manifestações; temas raros (ex.: "regularização fundiária quilombola") não aprendem; canais minoritários (presencial, carta) sub-representados | F1 por subgrupo (órgão, região, canal, tipologia); recall classes raras | Métricas por subgrupo obrigatórias no dashboard; oversampling + threshold adaptativo por classe rara; alerta se recall classe rara < 0,6 |

---

## 3. Decisões de Arquitetura Preliminares (para validação no PRD)

| Decisão | Opção Escolhida | Alternativas Consideradas | Rationale |
|---------|-----------------|---------------------------|-----------|
| **Modelo base tipologia/sentimento** | **BERTimbau-large** (pt-BR) fine-tuned multi-task (tipologia 6 classes + sentimento 3 classes + intensidade regressão) | mBERT, XLM-R, DistilBERTimbau, SVM/TF-IDF baseline | Melhor desempenho PT-BR jurídico/administrativo; multi-task compartilha representação; large cabe em 1x A100 (24GB) |
| **Topic modeling** | **BERTopic** com embeddings BERTimbau + UMAP (n_neighbors=15, min_dist=0.1) + HDBSCAN (min_cluster_size=10) + c-TF-IDF | LDA (sklearn), Top2Vec, GSDMM | BERTopic usa embeddings contextualizados; hierárquico; permite merge/split tópicos com supervisão humana; vocabulário controlado OGE via seed words |
| **Explicabilidade** | **SHAP (KernelExplainer)** para tipologia/sentimento + **regras léxicas** (palavras-chave por classe) como fallback auditável | LIME, Integrated Gradients, Attention weights | SHAP é model-agnostic, tem fundamentação teórica (Shapley values), aceito em auditoria; regras léxicas dão explicação "humana" imediata |
| **API Enriquecimento** | **FastAPI** (Python 3.11) + **ONNX Runtime** (modelo exportado ONNX) + **Redis** (cache embeddings recentes) | TorchServe, Triton, TF Serving, Flask | ONNX Runtime roda em CPU/GPU sem dependência PyTorch em produção; FastAPI nativo async, OpenAPI automático; latência < 200ms p95 CPU |
| **Orquestração pipelines** | **Apache Airflow** (Gov.br managed) ou **Prefect** (se interno) — DAGs: ingestão TAG → enriquecimento → agregação → alertas → relatório | Cron + scripts, Dagster, Kubeflow Pipelines | Airflow é padrão Gov.br; DAGs versionadas; retry/alerting nativo; integração KubernetesPodOperator |
| **Deploy** | **OpenShift Gov.br** (Kubernetes gerenciado) — Namespaces: dev, homolog, prod; GitOps (ArgoCD); Helm charts; Image registry interno (Harbor/Quay) | VMs bare-metal, AWS/Azure/GCP (vedado), Rancher local | Soberania de dados; conformidade LGPD/Decreto 10.046 (Gov.br); CI/CD aprovado; escala elástica GPUs |
| **Observabilidade** | **Prometheus + Grafana** (métricas: latência, throughput, erro, drift PSI, acurácia janela) + **Loki** (logs estruturados) + **Tempo** (traces) | SLO: latência P95 < 500ms, disponibilidade 99,5%, drift alerta < 24h | Stack aberta, padrão CNCF, roda on-prem; dashboards por pipeline |
| **Governança modelo** | **MLflow** (tracking + registry + projects) — versão semântica (v1.0.0, v1.1.0); promoção: staging → production após validação painel 5 analistas (F1 ≥ threshold) | DVC, Weights & Biases (cloud vedado), planilha manual | MLflow roda on-prem; lineage completo (dados → treino → validação → deploy); audit trail CGU/MP |

---

## 4. Critérios de Validação de Modelo (Gold Set + Monitoramento)

| Fase | Atividade | Responsável | Critério de Sucesso | Frequência |
|------|-----------|-------------|---------------------|------------|
| **Fase 0 (Semanas 1-3)** | Auditoria corpus TAG: amostragem estratificada (tipologia × órgão × ano); cálculo kappa; limpeza; rotulagem ativa n=2.000 | 3 Analistas Sêniores + Tech Lead | Kappa ≥ 0,75 por tipologia; gold set balanceado (min 200/class) | Única (início) |
| **Fase 1 (Semanas 4-8)** | Treino baseline (BERTimbau frozen head) → fine-tuning full; validação cruzada 5-fold; teste holdout 20% | ML Engineer | F1 macro tipologia ≥ 0,85; F1 macro sentimento ≥ 0,80; latência CPU < 500ms | Única (treino inicial) |
| **Fase 2 (Semanas 9-12)** | Human-in-the-loop: analistas validam amostra n=100/semana; feedback → retreino; deploy staging | 5 Analistas + ML Engineer | Taxa "confirmar" ≥ 85%; F1 staging ≥ 0,88 | Semanal (8 semanas) |
| **Produção (Contínuo)** | Monitoramento drift (PSI embeddings + KS scores); acurácia janela 30d (amostra n=200 rotulada por analistas); retreino mensal automático se drift > threshold | ML Engineer + Analista Validador | PSI < 0,1; acurácia 30d ≥ 0,85; retreino < 4h | Diário (monitor) / Mensal (retreino) |
| **Auditoria Trimestral** | Revisão completa: bias por subgrupo, explicabilidade SHAP em casos edge, conformidade LGPD, relatório para Ouvidor | Comitê Governança (Ouvidor, Adjunta, TI, Jurídico, Analista Sênior) | Zero não-conformidades críticas; plano ação para médias/baixas | Trimestral |

---

## 5. Opções Consideradas e Rejeitadas

| Opção | Por que rejeitada |
|-------|-------------------|
| **Modelo generativo (LLM 7B+ tipo LLaMA/Mistral) para classificação** | Custo GPU alto (VRAM > 24GB); latência > 2s; explicabilidade difícil; overkill para classificação 6+3 classes; risco alucinação em relatório legal |
| **Classificador rule-based (regex + dicionário)** | Baixa recall em linguagem natural variável; manutenção cara; não generaliza para temas emergentes; já tentado no passado (falhou) |
| **Cloud pública (AWS/Azure/GCP) para treino/inferência** | Vedado por LGPD/sigilo/anonimato; dados de denúncia não saem do perímetro Estadual; Gov.br é política de Estado |
| **Comprar solução pronta (SaaS ouvidoria/IA)** | Não existe no mercado para tipologia Lei 13.460 + vocabulário admin BA + integração TAG + relatório Art. 15; vendor lock-in; custo recorrente alto |
| **Topic modeling LDA (bag-of-words)** | Ignora contexto e sinonímia; temas fragmentados; não captura "posta de saúde" = "unidade básica"; BERTopic com embeddings contextualizados é superior |
| **Sentimento apenas polaridade (neg/pos)** | Neutro é classe majoritária em manifestações administrativas (solicitações, informações); intensidade distingue "reclamação leve" de "denúncia grave" |
| **Dashboard único para todos** | Analista precisa fila operacional (detalhe, ação); Gestor precisa visão agregada (heatmap, tendência); Ouvidor precisa alertas executivos; UX distintas |

---

## 6. Sizing Estimado (para Orçamento/Capacidade)

| Item | Estimativa | Base de Cálculo |
|------|------------|-----------------|
| **Manifestações/ano (rede 302)** | 15.000 – 40.000 | Cartilha: "milhares"; OGE central + 302 especializadas; sazonalidade |
| **Corpus histórico (3 anos)** | 45.000 – 120.000 | Acúmulo; taxa crescimento ~10%/ano |
| **Gold set Fase 0** | 2.000 rotuladas | 3 analistas × 10 dias × 20 manfs/dia × 3 rodadas; estratificado |
| **Validação mensal produção** | 200 manfs/mês | Amostra estatística (95% CI, 5% margem) + classes raras oversampled |
| **GPU treino (BERTimbau-large)** | 1x A100 40GB ou 2x A100 24GB | Batch 16, grad accum 4, 3 epochs ~ 4h; fine-tuning multi-task |
| **GPU inferência (produção)** | 1x T4 16GB (ONNX Runtime) | 15k manfs/ano → ~41/dia → < 1 req/s média; p95 < 200ms CPU ok, GPU para burst |
| **Storage (modelos + dados + logs)** | 500 GB – 1 TB | Modelos ~5 GB c/ versionamento; embeddings cache Redis 50 GB; logs Loki 30d 200 GB; dataset Parquet 100 GB |
| **Equipe mínima v1.0 (6 meses)** | 1 Tech Lead ML, 1 ML Engineer, 1 Backend/API, 1 DevOps/Infra, 1 UX/Design, 3 Analistas Sêniores (part-time 4h/sem), 1 PO OGE | Papéis não sobrepostos; analistas são SMEs, não FTEs dev |
| **Custo infra Gov.br (6 meses)** | R$ 150k – 300k | Estimado: GPU A100 spot ~R$ 8k/mês; CPU/RAM/storage ~R$ 15k/mês; rede/backup ~R$ 5k/mês |

---

## 7. Fluxo de Dados (Data Flow) — Visão Preliminar

```mermaid
flowchart LR
    subgraph TAG[TAG - Sistema de Ouvidoria]
        A[Manifestação Registrada] --> B{(API/DB Trigger)}
    end
    
    subgraph PLAT[Plataforma OGE-Insight]
        B --> C[Ingestão Batch/Stream]
        C --> D[Anonimização NER+Regras]
        D --> E[Enriquecimento: Tipologia + Sentimento + Tópicos]
        E --> F[Explicabilidade SHAP + Regras]
        F --> G[API Resposta → TAG]
        E --> H[Agregação Temporal]
        H --> I[Motor Alertas]
        H --> J[Data Warehouse Analítico]
    end
    
    subgraph CONSUMERS[Consumidores]
        G --> K[TAG: Campo enriquecido]
        I --> L[Dashboard Analista<br/>Dashboard Gestor<br/>WhatsApp/E-mail Ouvidor]
        J --> M[Exportador Art. 15<br/>Relatórios Ad-hoc<br/>BI Institucional]
    end
    
    subgraph GOV[Governança]
        N[MLflow Registry] --> O[Validação Painel Analistas]
        O --> P[Promote Staging→Prod]
        Q[Prometheus/Grafana] --> R[Drift Alert → Retreino]
    end
```

---

## 8. Glossário Técnico do Domínio

| Termo | Definição no Contexto OGE-BA |
|-------|-------------------------------|
| **Manifestação** | Registro de denúncia, reclamação, sugestão, elogio, solicitação ou informação (Lei 13.460 Art. 5º) |
| **Tipologia** | Classificação legal em 6 categorias (Cartilha §6) |
| **TAG** | Sistema de Ouvidoria e Gestão Pública — sistema oficial da rede (homenagem a Tomaz Antônio Gonzaga) |
| **OGE** | Ouvidoria Geral do Estado da Bahia — coordenadora da rede |
| **Ouvidoria Especializada** | Unidade de ouvidoria em cada secretaria/fundação/empresa/autarquia (302 no total) |
| **Art. 15** | Relatório de Gestão Anual obrigatório (Lei 13.460): volume, motivos, pontos recorrentes, providências |
| **Sigilo/Anonimato** | Manifestação sem identificação (anonima) ou com identificação protegida (sigilosa) — Cartilha §10 |
| **Diligenciar** | Pedido de complementação de informações ao cidadão (suspende prazo 5 dias) — Cartilha §9.1 |
| **Encaminhamento** | Envio da manifestação ao órgão competente para resposta — Fluxograma Etapa III |
| **Gold Set** | Dataset rotulado por especialistas (analistas sêniores) usado como ground truth para treino/validação |
| **Drift** | Mudança na distribuição dos dados de entrada (linguagem, temas, volume) que degrada performance do modelo |
| **PSI (Population Stability Index)** | Métrica estatística para detectar drift em features/embeddings (threshold típico: 0,1-0,2) |

---

## 9. Próximos Passos Imediatos (Pós-Brief)

1. **Agendar Discovery OGE** (Semana 1): Responder 7 Open Questions com stakeholders certos
2. **Spike Técnico TAG** (Semana 1): Acesso, schema, API, dono técnico — definir contrato de integração
3. **Auditoria Corpus + Kappa** (Semanas 1-3): Amostragem, limpeza, rotulagem ativa n=2.000
4. **Provisionar Infra Gov.br** (Paralelo Semanas 1-4): OpenShift namespace, GPU quota, registry, MLflow, Airflow
5. **Baseline Model** (Semanas 4-8): BERTimbau frozen → fine-tuning → validação cruzada → holdout
6. **Human-in-the-loop** (Semanas 9-12): 5 analistas validam n=100/semana → retreino → staging
7. **MVP Dashboard + API** (Semanas 8-14): FastAPI + React/Streamlit + integração TAG (adapter)
8. **Exportador Art. 15** (Semanas 12-16): Template Word + narrativa LLM fine-tuned em relatórios anteriores
9. **Piloto Controlado** (Semanas 16-20): 3 ouvidorias especializadas + OGE central; métricas sucesso
10. **Rollout Rede** (Semanas 20-26): Ondas de 50 ouvidorias; treinamento analistas; suporte dedicado

---

*Addendum versão 1.0 — 2026-07-15 — Para revisão conjunta com Product Brief (`brief.md`).*