---
title: "Plataforma OGE-Insight — DESIGN.md"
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
---

# DESIGN.md — Plataforma OGE-Insight

> Visual identity spine per Google Labs DESIGN.md spec. Owns **how it looks**.
> Cross-referenced by EXPERIENCE.md via `{path.to.token}` syntax.
> Both spines win on conflict with any mock, wireframe, or import.

## Brand & Style

- **Personality**: Confiável, claro, humano. Tom de serviço público moderno — nem burocrático, nem informal.
- **Vibe**: "Copiloto da Ouvidoria" — tecnologia a serviço do cidadão. Profissional, acolhedor, transparente.
- **Inspiração visual**: Gov.uk, Nubank, TailwindUI — limpo, espaçado, tipografia legível, cores com propósito semântico.
- **Anti-inspiração**: Portais gov.br antigos (cinza, denso, links azuis sublinhados), sistemas ERP poluídos.

## Colors

### Brand Palette

| Token | Hex | Uso |
|-------|-----|-----|
| `{colors.brand.primary}` | `#1B3A5C` | Azul profundo — barras, headers, links, botões primários |
| `{colors.brand.secondary}` | `#2E7D32` | Verde institucional — acentos, badges "confirmado", sucesso |
| `{colors.brand.accent}` | `#F5A623` | Âmbar — alertas, badges "atenção", ícones de sentimento neutro |
| `{colors.brand.surface}` | `#F8FAFC` | Fundo principal (slate-50) |
| `{colors.brand.card}` | `#FFFFFF` | Cards, modais, dropdowns |

### Semantic Palette

| Token | Hex | Uso |
|-------|-----|-----|
| `{colors.semantic.error}` | `#DC2626` | Sentimento negativo, badges crítico, erros |
| `{colors.semantic.warning}` | `#F59E0B` | Atenção, sentimento neutro, SLA em risco |
| `{colors.semantic.success}` | `#16A34A` | Sentimento positivo, confirmado, sucesso |
| `{colors.semantic.info}` | `#0EA5E9` | Informativo, dicas, badges de tópico |
| `{colors.semantic.muted}` | `#94A3B8` | Texto secundário, labels, placeholders |

### Surface Palette

| Token | Hex | Uso |
|-------|-----|-----|
| `{colors.surface.page}` | `#F1F5F9` | Fundo de página (slate-100) |
| `{colors.surface.card}` | `#FFFFFF` | Cards, modais, dropdowns |
| `{colors.surface.sidebar}` | `#0F172A` | Sidebar escura (slate-900) |
| `{colors.surface.hover}` | `#F8FAFC` | Hover em linhas de tabela |
| `{colors.surface.border}` | `#E2E8F0` | Bordas de cards, inputs, tabelas |

### Semantic Tokens

| Token | Hex | Uso |
|-------|-----|-----|
| `{colors.semantic.negative}` | `#DC2626` | Badge "Crítico", sentimento negativo, alerta vermelho |
| `{colors.semantic.negative.bg}` | `#FEF2F2` | Fundo badge negativo |
| `{colors.semantic.neutral}` | `#F59E0B` | Badge "Atenção", sentimento neutro, SLA risco |
| `{colors.semantic.neutral.bg}` | `#FFFBEB` | Fundo badge atenção |
| `{colors.semantic.positive}` | `#16A34A` | Sentimento positivo, badge "confirmado", sucesso |
| `{colors.semantic.positive.bg}` | `#F0FDF4` | Fundo badge positivo |
| `{colors.semantic.info}` | `#0EA5E9` | Badge informativo, dicas, tópicos |
| `{colors.semantic.info.bg}` | `#F0F9FF` | Fundo badge informativo |

### Chart Palette

| Token | Hex | Uso |
|-------|-----|-----|
| `{colors.chart.sentiment.neg}` | `#EF4444` | Barra/linha sentimento negativo |
| `{colors.chart.sentiment.neu}` | `#F59E0B` | Barra/linha sentimento neutro |
| `{colors.chart.sentiment.pos}` | `#22C55E` | Barra/linha sentimento positivo |
| `{colors.chart.volume}` | `#3B82F6` | Barra volume de manifestações |
| `{colors.chart.gradient}` | `#1B3A5C → #3B82F6` | Gradiente decorativo em headers e hero cards |

## Typography

| Token | Value | Uso |
|-------|-------|-----|
| `{typography.family.sans}` | `Inter, system-ui, -apple-system, sans-serif` | Corpo, headings, labels — tudo |
| `{typography.family.mono}` | `JetBrains Mono, monospace` | Código, dados brutos, IDs, hashes |
| `{typography.scale.h1}` | `text-2xl font-bold tracking-tight` | Título de página / dashboard |
| `{typography.scale.h2}` | `text-xl font-semibold` | Título de seção / card |
| `{typography.scale.h3}` | `text-base font-medium` | Subtítulo, label de grupo |
| `{typography.scale.body}` | `text-sm leading-relaxed` | Corpo de texto, descrições |
| `{typography.scale.small}` | `text-xs text-muted-foreground` | Metadados, timestamps, badges |
| `{typography.scale.mono}` | `text-xs font-mono` | IDs, hashes, códigos |

## Layout & Spacing

| Token | Value | Uso |
|-------|-------|-----|
| `{layout.maxWidth}` | `max-w-7xl mx-auto` | Container principal |
| `{layout.sidebar}` | `w-64 shrink-0` | Sidebar fixa à esquerda |
| `{layout.gap.page}` | `gap-6 p-6` | Espaçamento entre seções |
| `{layout.gap.card}` | `gap-4 p-4` | Espaçamento interno de cards |
| `{layout.gap.tight}` | `gap-2` | Espaçamento entre itens relacionados |
| `{layout.radius.card}` | `rounded-xl` | Cards e containers |
| `{layout.radius.button}` | `rounded-lg` | Botões e inputs |
| `{layout.radius.badge}` | `rounded-full` | Badges e tags |

## Elevation & Depth

| Token | Value | Uso |
|-------|-------|-----|
| `{elevation.card}` | `shadow-sm border border-slate-200` | Cards padrão — sombra leve, borda sutil |
| `{elevation.card.hover}` | `shadow-md border border-slate-200` | Card em hover |
| `{elevation.dropdown}` | `shadow-lg border border-slate-200` | Menus, dropdowns, modais |
| `{elevation.sidebar}` | `shadow-none` | Sidebar — sem sombra, cor sólida |
| `{elevation.modal}` | `shadow-2xl border border-slate-200` | Modais e diálogos |

## Shapes

| Token | Value | Uso |
|-------|-------|-----|
| `{shapes.card}` | `rounded-xl` | Cards de dashboard, métricas |
| `{shapes.button}` | `rounded-lg` | Botões |
| `{shapes.badge}` | `rounded-full` | Badges de status, sentimento, tópicos |
| `{shapes.input}` | `rounded-lg` | Inputs, selects, search bars |
| `{shapes.avatar}` | `rounded-full` | Avatares, ícones de persona |
| `{shapes.chip}` | `rounded-md` | Chips de filtro, tags de tópico |

## Components

### Card
```
{components.card}
  bg-white rounded-xl shadow-sm border border-slate-200 p-4
  hover:shadow-md transition-shadow duration-200
```

### Button
| Variant | Classes | Uso |
|---------|---------|-----|
| `{components.button.variants.primary}` | `bg-blue-900 text-white hover:bg-blue-800 rounded-lg px-4 py-2 text-sm font-medium transition-colors` | Ação principal (confirmar, gerar relatório) |
| `{components.button.variants.secondary}` | `bg-white text-slate-700 border border-slate-300 hover:bg-slate-50 rounded-lg px-4 py-2 text-sm font-medium transition-colors` | Ação secundária (cancelar, voltar) |
| `{components.button.variants.ghost}` | `text-slate-600 hover:bg-slate-100 rounded-lg px-3 py-2 text-sm transition-colors` | Ação terciária (editar, visualizar) |
| `{components.button.variants.danger}` | `bg-red-600 text-white hover:bg-red-700 rounded-lg px-4 py-2 text-sm font-medium transition-colors` | Ação destrutiva (excluir, arquivar) |
| `{components.button.variants.icon}` | `p-2 rounded-lg hover:bg-slate-100 text-slate-600` | Botão apenas ícone |

### Badge
| Variant | Classes | Uso |
|---------|---------|-----|
| `{components.badge.critical}` | `bg-red-50 text-red-700 border border-red-200 rounded-full px-2.5 py-0.5 text-xs font-medium` | 🔴 Crítico |
| `{components.badge.warning}` | `bg-amber-50 text-amber-700 border border-amber-200 rounded-full px-2.5 py-0.5 text-xs font-medium` | 🟡 Atenção |
| `{components.badge.success}` | `bg-green-50 text-green-700 border border-green-200 rounded-full px-2.5 py-0.5 text-xs font-medium` | 🟢 Rotina / Confirmado |
| `{components.badge.info}` | `bg-sky-50 text-sky-700 border border-sky-200 rounded-full px-2.5 py-0.5 text-xs font-medium` | Informativo / Tópico |
| `{components.badge.neutral}` | `bg-slate-100 text-slate-600 border border-slate-200 rounded-full px-2.5 py-0.5 text-xs font-medium` | Neutro / Padrão |

### Card Metric
```
{components.card.metric}
  bg-white rounded-xl shadow-sm border border-slate-200 p-4
  flex flex-col gap-1
  <span class="text-xs text-slate-500 font-medium uppercase tracking-wide">{label}</span>
  <span class="text-2xl font-bold text-slate-900">{value}</span>
  <span class="text-xs text-slate-500">{change} vs. período anterior</span>
```

### Card Manifestação (Fila Analista)
```
{components.card.manifestacao}
  bg-white rounded-xl shadow-sm border border-slate-200 p-4
  flex items-start gap-4
  [Badge Risco] [Info: ID, Data, Órgão] [Sentimento] [Tópico] [Ações]
  hover:border-blue-300 hover:shadow-md transition-all cursor-pointer
```

### Table
```
{components.table}
  w-full text-sm
  thead: bg-slate-50 text-slate-600 font-medium uppercase tracking-wide text-xs
  tbody: divide-y divide-slate-100
  tr: hover:bg-slate-50 transition-colors
  td: py-3 px-4
```

### Input
```
{components.input}
  w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm
  placeholder:text-slate-400
  focus:outline-none focus:ring-2 focus:ring-blue-900/20 focus:border-blue-900
  disabled:bg-slate-50 disabled:text-slate-400
```

### Select
```
{components.select}
  w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm
  focus:outline-none focus:ring-2 focus:ring-blue-900/20 focus:border-blue-900
```

### Sidebar
```
{components.sidebar}
  w-64 h-screen bg-slate-900 text-white flex flex-col shrink-0
  [Logo / Nome do sistema no topo]
  [Nav items com ícone + label, active state: bg-blue-900/40 text-white]
  [User info + logout no final]
```

### Tabs
```
{components.tabs}
  flex border-b border-slate-200
  tab: px-4 py-2 text-sm font-medium text-slate-600 hover:text-slate-900 border-b-2 border-transparent
  tab.active: text-blue-900 border-b-2 border-blue-900
```

## Do's and Don'ts

| Do | Don't |
|----|-------|
| Usar cards brancos com sombra leve para separar conteúdo | Usar fundos cinza escuros ou texturas pesadas |
| Badges arredondados com cor de fundo suave + texto contrastante | Badges sem fundo ou só com borda (ilegível) |
| Espaçamento generoso (pelo menos p-4 em cards) | Conteúdo apertado, sem respiro |
| Uma ação principal por card (botão destacado) | Múltiplos botões primários competindo |
| Gradiente sutil no header para dar identidade | Gradientes agressivos que distraem |
| Texto sempre em PT-BR claro, sem jargão técnico | Inglês, siglas não explicadas, linguagem de ML |
| Feedback visual em toda interação (hover, focus, active) | Estados sem feedback — usuário não sabe se clicou |
