---
title: "Plataforma OGE-Insight — EXPERIENCE.md"
status: draft
created: "2026-07-21"
updated: "2026-07-21"
project: "bmad"
product: "Plataforma OGE-Insight"
author: "Bruno"
intent: "create"
source_prd: "../prds/prd-bmad-2026-07-15/prd.md"
source_brief: "../briefs/brief-bmad-2026-07-15/brief.md"
version: "0.1.0"
design_ref: "DESIGN.md"
---

# EXPERIENCE.md — Plataforma OGE-Insight

> Behavioral & flow spine. Owns **how it works**.
> Cross-references DESIGN.md tokens via `{path.to.token}` syntax.
> Both spines win on conflict with any mock, wireframe, or import.

## Foundation

### Form-Factor
- **MVP**: Web desktop (1280px+), responsivo até 1024px
- **4 dashboards** (rotas separadas): `/analista`, `/gestor`, `/ouvidoria`, `/orgao`
- **Upload CSV**: página inicial única para importar dados
- **Mobile**: não é prioridade MVP — mas layout não quebra em < 1024px

### UI System
- **Framework**: React + Tailwind CSS + shadcn/ui
- **Componentes base**: shadcn/ui (Button, Card, Badge, Table, Tabs, Select, Input, Dialog)
- **Ícones**: Lucide React
- **Gráficos**: Recharts (barras, linhas, pizza, heatmap simples)
- **Tabelas**: TanStack Table (filtro, ordenação, paginação)
- **Estado global**: React Context + useReducer (MVP não precisa de Redux/Zustand)

### Design Identity Reference
Visual identity defined in **[DESIGN.md](./DESIGN.md)** — this spine references tokens by name (e.g., `{colors.semantic.error}`, `{typography.scale.h1}`, `{components.button.variants.primary}`).

---

## Information Architecture

### Sitemap (MVP)

```
/ (Home — Upload CSV)
├── /analista       → Dashboard Analista (fila priorizada)
├── /gestor         → Dashboard Gestor (heatmap, alertas)
├── /ouvidoria      → Visão Estratégica (KPIs, briefing, Art. 15)
└── /orgao          → Painel Órgão Fiscalizado (minhas demandas)
```

### Navigation
- **Sidebar fixa** `{components.sidebar}` à esquerda com 5 itens:
  1. Início (upload CSV)
  2. Dashboard Analista
  3. Dashboard Gestor
  4. Visão Estratégica
  5. Meu Órgão
- **Header** com nome do sistema "OGE-Insight" + avatar do usuário + dropdown de perfil
- **Breadcrumb** opcional em páginas internas

---

## Information Architecture

### Sitemap (MVP)

```
/                           → Upload CSV + visão geral
├── /analista               → Fila priorizada + painel de classificação
├── /gestor                 → Heatmap + alertas + visão rede
├── /ouvidoria              → KPIs estratégicos + exportador Art. 15
└── /orgao                  → Minhas demandas + visão agregada
```

### Navegação
- Sidebar `{components.sidebar}` sempre visível à esquerda
- Item ativo destacado com fundo azul escuro
- Breadcrumb simples no topo de cada página (ex.: `Início > Dashboard Analista`)
- Caminho atual destacado na sidebar

---

## Voice and Tone

### Princípios
- **Claro** — frases curtas, sem juridiquês. "47 denúncias de merenda no sertão" em vez de "47 manifestações tipologia DENÚNCIA associadas ao tema Merenda Escolar na região do Sertão."
- **Humano** — "Fila de trabalho" em vez de "Queue de manifestações". "O que está pegando fogo" em vez de "Anomalias detectadas".
- **Confiável** — números sempre com fonte. "Classificado por IA v1.2" + "Confirmado por Maria, 21/07 14:30".
- **Empoderador** — "Você triou 38 hoje" em vez de "38 manifestações processadas".

### Microcopy Patterns

| Contexto | Padrão | Exemplo |
|----------|--------|---------|
| Empty state (sem dados) | "Nenhuma manifestação encontrada. [Ação]" | "Nenhuma manifestação encontrada. Faça upload de um CSV para começar." |
| Loading | Skeleton loader (shadcn/ui Skeleton) | Cards cinza pulsando enquanto carrega |
| Erro | "Não foi possível carregar. [Ação]" | "Não foi possível carregar a fila. Tente novamente." |
| Sucesso | "Feito!" + feedback visual sutil | "Classificação confirmada!" com badge verde |
| Confirmação | "Tem certeza?" + [Cancelar] [Confirmar] | "Descartar alterações não salvas?" |
| Empty state (filtro) | "Nenhum resultado para esses filtros. [Limpar filtros]" | "Nenhuma manifestação encontrada. Tente limpar os filtros." |
| Empty state (CSV) | "Faça upload de um arquivo CSV para começar." + ilustração | Tela inicial com botão de upload destacado |

---

## Component Patterns

### Upload CSV (Tela Inicial)
```
Estado: SEM_DADOS
- Ilustração central (upload icon + gráfico vazio)
- Título: "Bem-vindo ao OGE-Insight"
- Subtítulo: "Faça upload do arquivo CSV com as manifestações para começar a análise."
- Botão primário: "Upload CSV" → abre seletor de arquivos
- Drag & drop zone: "Arraste seu arquivo CSV aqui"
- Formato esperado: CSV com colunas: id, texto, data, orgao, municipio, canal, tipologia (opcional)
- Após upload: preview das primeiras 5 linhas + botão "Processar"
```

---

## Component Patterns

### Upload Zone
```
[Componente: UploadZone]
- Drag & drop nativo (HTML5) + clique para selecionar
- Aceita apenas .csv
- Validação no client: cabeçalho obrigatório (id, texto), encoding UTF-8
- Preview: tabela com primeiras 5 linhas após seleção
- Botão "Processar" → redireciona para /analista
- Estado de erro: "Arquivo inválido. Verifique se as colunas 'id' e 'texto' existem."
```

### Fila Priorizada (Dashboard Analista)
```
[Componente: FilaPriorizada]
- Lista vertical de cards `{components.card.manifestacao}`
- Ordenação padrão: score de risco (decrescente)
- Cada card mostra:
  [Badge Risco] [ID resumido] [Órgão] [Data] [Sentimento ícone+cor] [Tópico principal]
- Ao clicar no card → expande painel lateral com detalhes
- Ações no card: [Confirmar] [Corrigir] [Ver detalhes]
- Scroll infinito ou paginação (20 por página)
```

### Painel Lateral (Detalhe da Manifestação)
```
[Componente: PainelLateral]
- Abre da direita (slide-in, 480px)
- Overlay semi-transparente atrás
- Cabeçalho: ID + Badge Risco + Botão fechar (X)
- Seção "Classificação Sugerida":
  - Tipologia (com confiança %)
  - Sentimento (ícone + label + intensidade 1-5)
  - Tópicos extraídos (tags clicáveis)
- Seção "Explicação":
  - "Classificamos como Denúncia porque:"
  - Lista de trechos destacados do texto original
  - Score SHAP por feature
- Seção "Ações":
  - [Confirmar] {components.button.variants.primary}
  - [Corrigir] → abre dropdown com opções de correção
  - [Ver texto completo] → modal com texto original
- Feedback: após confirmar/corrigir, badge verde "Confirmado por você" aparece
```

### Filtro Combinado
```
[Componente: FiltroBar]
- Barra horizontal com filtros em linha
- Filtros: Período (date range), Órgão (select), Município (select), Tipo (multi-select), Sentimento (select), Tópico (select)
- Botão "Limpar filtros" à direita
- Cada filtro tem label clara + valor selecionado visível
- Mobile: empilha verticalmente
```

### KPI Card
```
[Componente: KPICard]
- Card `{components.card.metric}`
- Ícone semântico à esquerda (opcional)
- Label em uppercase small
- Valor em destaque (text-2xl font-bold)
- Variação vs. período anterior (verde se positivo, vermelho se negativo)
- Tooltip com definição da métrica
```

### Heatmap (Gestor)
```
[Componente: HeatmapGrid]
- Grid de cards 302 ouvidorias (scroll vertical, lazy load)
- Cada card: sigla órgão + badge sentimento predominante + volume
- Cor de fundo do card: gradiente semântico (verde → âmbar → vermelho) conforme sentimento médio
- Clique: filtra dashboard para aquele órgão
- Busca por nome/sigla no topo
```

### Timeline de Sentimento
```
[Componente: SentimentTimeline]
- Gráfico de linha (Recharts) com 3 séries: Negativo, Neutro, Positivo
- Eixo X: tempo (dia/semana/mês configurável)
- Eixo Y: % do total de manifestações no período
- Tooltip ao hover: data, % cada sentimento, volume total
- Área sombreada para períodos de alerta
```

### Tabela de Manifestações
```
[Componente: ManifestacaoTable]
- TanStack Table com:
  - Colunas: ID, Data, Órgão, Município, Tipologia, Sentimento, Tópicos, Status
  - Ordenação por qualquer coluna (clicar no header)
  - Filtro por texto livre (busca em todas as colunas)
  - Paginação (20, 50, 100)
  - Seleção múltipla para ações em lote
- Linha clicável → abre PainelLateral
- Badges de sentimento com cor semântica
```

---

## State Patterns

### Global States (por dashboard)

| State | Trigger | UI |
|-------|---------|-----|
| `LOADING` | Primeiro carregamento ou nova consulta | Skeleton cards (shadcn/ui Skeleton) em grid |
| `EMPTY` | Nenhum dado encontrado (filtro ou CSV vazio) | Ilustração + mensagem + CTA |
| `ERROR` | Falha na leitura do CSV ou processamento | Card vermelho com mensagem + botão "Tentar novamente" |
| `STALE` | Dados carregados há > 5 min sem atualização | Badge "Dados de {hora}" + botão "Atualizar" sutil |
| `LOADING_MORE` | Paginação carregando próxima página | Spinner no final da lista |
| `SUCCESS` | Dados carregados e atualizados | Estado normal, sem indicação extra |

### Upload States

| State | UI |
|-------|-----|
| `UPLOAD_IDLE` | Drag zone + botão "Upload CSV" |
| `UPLOAD_DRAGGING` | Drag zone com borda azul destacada + "Solte para enviar" |
| `UPLOAD_PREVIEW` | Preview 5 linhas + nome do arquivo + botão "Processar" |
| `UPLOAD_PROCESSING` | Spinner + "Analisando manifestações..." + barra de progresso |
| `UPLOAD_SUCCESS` | Redirect para /analista com toast "CSV processado com sucesso!" |
| `UPLOAD_ERROR` | Card vermelho + mensagem específica do erro + botão "Tentar novamente" |

### Card States (Manifestação na Fila)

| State | UI |
|-------|-----|
| `PENDING` | Card normal, badge de risco visível, botões [Confirmar] [Corrigir] habilitados |
| `CONFIRMING` | Botão [Confirmar] desabilitado + spinner pequeno + "Salvando..." |
| `CONFIRMED` | Badge verde "Confirmado" + timestamp + nome do analista. Botões desabilitados |
| `CORRECTING` | Dropdown aberto com opções de correção + botão "Salvar correção" |
| `CORRECTED` | Badge âmbar "Corrigido" + label "Você corrigiu para: {nova classificação}" |
| `ERROR_SAVE` | Badge vermelho "Erro ao salvar" + botão "Tentar novamente" |

### Filter States

| State | UI |
|-------|-----|
| `FILTERS_DEFAULT` | Todos os filtros vazios, dados completos |
| `FILTERS_ACTIVE` | Badge "Filtros ativos (3)" + botão "Limpar" visível |
| `FILTERS_NO_RESULTS` | Card "Nenhum resultado" + sugestão "Tente limpar os filtros" |
| `FILTERS_LOADING` | Skeleton nas linhas da tabela |

---

## Interaction Primitives

| Interação | Comportamento |
|-----------|---------------|
| **Click** | Botões: feedback visual imediato (scale 0.97 + cor hover). Links: sublinhado no hover |
| **Hover** | Cards: `shadow-sm → shadow-md` + borda sutil. Linhas tabela: fundo `slate-50` |
| **Focus** | Inputs: ring azul `{components.input}`. Navegação teclado: outline visível |
| **Keyboard** | Tab order lógico (sidebar → conteúdo principal → ações). Enter/Space ativa botões. Escape fecha painel lateral |
| **Drag & Drop** | Upload CSV: borda azul destaca + "Solte para enviar" |
| **Scroll** | Painel lateral: scroll interno. Tabelas: scroll horizontal se muitas colunas |

---

## Accessibility Floor

| Requisito | Implementação |
|-----------|---------------|
| **WCAG 2.1 AA** | Contraste ≥ 4.5:1 texto normal, ≥ 3:1 texto grande |
| **Semântica HTML** | `<nav>`, `<main>`, `<aside>`, `<section>`, `<article>`, `<table>` |
| **ARIA labels** | Botões ícone: `aria-label`. Regiões dinâmicas: `aria-live="polite"`. Menus: `role="navigation"` |
| **Navegação teclado** | Tab order lógico. Skip link "Pular para conteúdo" no topo. Escape fecha painel lateral |
| **Focus visible** | `focus-visible:ring-2 focus-visible:ring-blue-900` em todos os elementos interativos |
| **Leitor de tela** | Badges semânticos (não só cor). Gráficos com `aria-label` descritivo. Tabelas com `<caption>` |
| **Redução de movimento** | `prefers-reduced-motion: no animation` em transições e skeleton |

---

## Key Flows

### Flow 0: Upload CSV (Tela Inicial)
```
1. Usuário acessa "/" → vê tela de boas-vindas com upload zone
2. Arrasta ou clica para selecionar arquivo CSV
3. Sistema valida: colunas obrigatórias (id, texto), encoding UTF-8
4. Preview: tabela com primeiras 5 linhas
5. Botão "Processar" → loading → redireciona para /analista
6. Toast: "CSV processado com sucesso! {n} manifestações analisadas."
```

### Flow 1: Analista — Fila Priorizada (UJ-1)

```
1. Login → /analista
2. Sidebar item "Dashboard Analista" ativo
3. Header: "Fila de Trabalho" + badge "{n} manifestações"
4. Cards de manifestação ordenados por score de risco (decrescente)
5. Cada card: Badge 🔴/🟡/🟢 + ID + Órgão + Data + Sentimento (ícone+cor) + Tópico principal
6. Clica no card → PainelLateral abre à direita
7. Painel mostra:
   - Classificação sugerida (tipologia + confiança %)
   - Sentimento (ícone + label + intensidade 1-5)
   - Tópicos extraídos (tags)
   - "Por que classificamos assim?" — trechos destacados do texto
   - Botões [Confirmar] {components.button.variants.primary} e [Corrigir] {components.button.variants.secondary}
8. Clica [Confirmar] → badge verde "Confirmado" + feedback toast
9. Clica [Corrigir] → dropdown com opções → seleciona → [Salvar] → badge âmbar "Corrigido"
10. Card volta para fila com badge atualizado
```

### Flow 2: Gestor — Visão da Rede (UJ-2)

```
1. /gestor → Dashboard carrega em < 3s
2. Topo: 4 KPIs (Total manifestações, % prazo, Sentimento médio, Alertas ativos)
3. Aba "Heatmap": grid de 302 ouvidorias com cor semântica (verde→âmbar→vermelho)
   - Busca por nome/sigla no topo
   - Clique em ouvidoria → filtra dashboard para aquela
4. Aba "Alertas": lista de alertas ativos com severidade, métrica, ação sugerida
5. Aba "Temas": ranking de tópicos + timeline de sentimento
6. Botão "Exportar Relatório" → gera PDF/CSV
```

### Flow 2: Ouvidoria — Visão Estratégica (UJ-3)

```
1. /ouvidoria → 4 KPIs no topo (Volume, % Prazo, Sentimento Rede, Alertas Ativos)
2. Gráfico "Evolução do Sentimento" (linha 3 séries, últimos 12 meses)
3. Tabela "Top 5 Órgãos por Volume" + sentimento médio
4. Seção "Alertas Críticos" — cards com ação sugerida
5. Botão "Gerar Briefing" → modal com preview + [Exportar PDF]
6. Botão "Exportar Art. 15" → gera documento Word com seções pré-preenchidas
```

### Flow 2: Gestor — Alerta + Drill-down (UJ-2)

```
1. Alerta chega via notificação no dashboard (badge "3 alertas novos")
2. Aba "Alertas" mostra cards:
   - 🔴 "Pico sentimento negativo — Saúde/Feira de Santana (+300% 48h)"
   - 🟡 "SLA risco — 12 ouvidorias com >20% vencendo"
   - 🟢 "Tema emergente — Transporte em 8 municípios"
3. Clica no alerta → filtra dashboard para aquele recorte
4. Heatmap destaca órgãos afetados
5. Tabela abaixo mostra manifestações daquele recorte
6. Botão "Gerar Relatório" → exporta resumo executivo
```

### Flow 3: Ouvidora — Briefing Estratégico (UJ-3)

```
1. /ouvidoria → visão executiva carrega
2. KPIs no topo com comparativo vs. ano anterior
3. Gráfico "Evolução do Sentimento" (12 meses, linha 3 séries)
4. Tabela "Top 5 Temas Emergentes" com volume e crescimento %
5. Seção "Alertas Críticos" — cards com ação sugerida
6. Botão "Gerar Briefing Governador" → modal:
   - Preview do PDF 1-página
   - Campos editáveis: período, observações
   - [Exportar PDF] → download
7. Botão "Exportar Art. 15" → gera documento Word
```

### Flow 4: Órgão — Minhas Demandas (UJ-4)

```
1. /orgao → feed de demandas encaminhadas ao órgão
2. Topo: 3 KPIs (Demandas ativas, % prazo, Sentimento médio)
3. Tabela de demandas com: ID, Data, Tipo, Sentimento, Tema, Prazo, Status
4. Clique na demanda → PainelLateral com detalhes + sugestão de resposta
5. Aba "Benchmarking": "Outros órgãos resolveram {tema} assim:"
   - Cards anônimos com solução + tempo médio de resolução
6. Aba "Sazonalidade": alerta preventivo se padrão histórico identificado
```

---

## Key Flows

### Upload + Análise (Fluxo Principal)

```
1. Usuário acessa "/" → UploadZone
2. Seleciona CSV → preview 5 linhas
3. Clica "Processar"
4. Sistema lê CSV, aplica VADER em cada `texto`, extrai:
   - compound score (-1 a 1) → sentimento (neg/neu/pos)
   - Intensidade (1-5 baseada em |compound|)
   - Tipologia via regras léxicas simples (palavras-chave por classe)
   - Tópicos via contagem de bigramas frequentes
5. Redireciona para /analista com dados processados
6. Toast: "{n} manifestações analisadas em {x}s"
```

### Confirmar / Corrigir Classificação

```
1. Analista abre PainelLateral de uma manifestação
2. Vê classificação sugerida + trechos destacados + score de confiança
3. Se concorda → clica [Confirmar]
   - Botão desabilita, mostra spinner, depois badge verde "Confirmado"
   - Registro: {user, timestamp, ação: "confirmar", versão_modelo}
4. Se discorda → clica [Corrigir]
   - Dropdown abre com opções de correção (tipologia, sentimento, tópicos)
   - Ajusta → clica [Salvar Correção]
   - Badge âmbar "Corrigido" + label "Você corrigiu para: {nova classificação}"
   - Registro: {user, timestamp, ação: "corrigir", original, correção}
5. Card volta para fila com badge atualizado
```

### Filtro + Busca

```
1. FiltroBar no topo de cada dashboard
2. Qualquer filtro alterado → recarrega dados automaticamente (debounce 300ms)
3. Badge "Filtros ativos (N)" aparece ao lado do título
4. Botão "Limpar filtros" → reseta tudo
5. Se resultado vazio → card "Nenhum resultado" + botão "Limpar filtros"
```

### Exportar Relatório

```
1. Botão "Exportar Relatório" no dashboard Gestor / Ouvidoria
2. Modal "Gerar Relatório" com opções:
   - Período (date range)
   - Formato (PDF, Word, CSV)
   - Incluir gráficos? (sim/não)
3. [Gerar] → loading → download automático
4. Toast: "Relatório gerado com sucesso!"
```

---

## Responsive & Platform

| Breakpoint | Comportamento |
|------------|---------------|
| ≥ 1280px | Layout completo: sidebar + conteúdo + painel lateral |
| 1024px - 1279px | Sidebar recolhível (ícone hamburger). Grid 2 colunas vira 1 coluna |
| < 1024px | Sidebar vira drawer (overlay). Painel lateral ocupa tela cheia. Tabelas com scroll horizontal |
| < 768px | Cards empilhados. KPIs em grid 2×2. Gráficos simplificados |

### MVP Responsivo — Regras Práticas

- Sidebar: `hidden lg:flex` + drawer mobile com `Sheet` (shadcn/ui)
- Grid de cards: `grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4`
- Tabelas: scroll horizontal em < 1024px, colunas essenciais apenas em mobile
- Painel lateral: `w-full sm:w-[480px]` em mobile ocupa tela inteira
- Botões: full width em mobile, inline em desktop
- Filtros: empilhados em mobile, inline row em desktop

---

## Inspiration & Anti-patterns

### Inspiration
- **Gov.uk**: Clareza tipográfica, hierarquia visual impecável, tons de azul institucional
- **Nubank**: Cards brancos, espaçamento generoso, cores semânticas óbvias, microcopy humano
- **TailwindUI**: Componentes limpos, shadows sutis, transições suaves
- **Linear**: Sidebar escura elegante, foco no conteúdo, animações mínimas e precisas

### Anti-patterns
- **Portal da Transparência (versão antiga)**: Tabelas densas, links azuis sublinhados, sem hierarquia visual
- **SAP / sistemas ERP**: Múltiplas ações por linha, labels técnicos, sem feedback visual
- **Dashboards genéricos (Grafana cru)**: Gráficos sem contexto, sem narrativa, sem ação sugerida
- **Over-engineering**: Animações complexas, gradientes excessivos, 3D charts — MVP não precisa
