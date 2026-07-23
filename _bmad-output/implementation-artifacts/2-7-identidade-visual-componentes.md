# Story 2.7: Identidade Visual — Cores, Tipografia e Componentes Base

Status: ready-for-dev

## Story

As a desenvolvedor,
I want aplicar a identidade visual completa (cores, tipografia, badges, cards, botões, métricas),
so that o sistema tenha aparência profissional e consistente.

## Acceptance Criteria

1. **Given** o tema Streamlit está configurado
   **When** a aplicação carrega
   **Then** a paleta de cores é aplicada: primary #1B3A5C, secondary #2E7D32, accent #F5A623, fundo #F8FAFC
   **And** badges semânticos são implementados com cor + texto (🔴 crítico/🟡 atenção/🟢 sucesso/🔵 info)
   **And** cards usam bg-white, shadow-sm, border, rounded-xl com hover shadow-md
   **And** botões têm variantes: primary (bg-blue-900), secondary (borda), ghost (texto), danger (red)

2. **Given** um KPI precisa ser exibido
   **When** o componente CardMetric é renderizado
   **Then** mostra label em uppercase small, valor em destaque (text-2xl), variação com cor semântica
   **And** tooltip explicativo no hover

## Tasks / Subtasks

- [ ] Configurar paleta de cores em CSS (assets/style.css)
- [ ] Implementar badges semânticos (critical, warning, success, info, neutral)
- [ ] Implementar cards com sombra e hover
- [ ] Implementar botões com variantes (primary, secondary, ghost, danger)
- [ ] Implementar CardMetric (label, valor, variação)
- [ ] Aplicar tipografia Inter como fonte padrão
- [ ] Implementar componentes em app/app.py usando CSS customizado

## Dev Notes

### Paleta de Cores (CSS)

```css
:root {
  /* Brand */
  --color-primary: #1B3A5C;
  --color-secondary: #2E7D32;
  --color-accent: #F5A623;
  --color-surface: #F8FAFC;
  --color-card: #FFFFFF;
  
  /* Semantic */
  --color-error: #DC2626;
  --color-warning: #F59E0B;
  --color-success: #16A34A;
  --color-info: #0EA5E9;
  --color-muted: #94A3B8;
  
  /* Surfaces */
  --color-page: #F1F5F9;
  --color-border: #E2E8F0;
  --color-hover: #F8FAFC;
}
```

### Badges

```css
.badge {
  display: inline-block;
  padding: 0.25rem 0.625rem;
  border-radius: 9999px;
  font-size: 0.75rem;
  font-weight: 500;
}

.badge-critical { background: #fef2f2; color: #dc2626; border: 1px solid #fecaca; }
.badge-warning { background: #fffbeb; color: #f59e0b; border: 1px solid #fed7aa; }
.badge-success { background: #f0fdf4; color: #16a34a; border: 1px solid #bbf7d0; }
.badge-info { background: #f0f9ff; color: #0ea5e9; border: 1px solid #bae6fd; }
.badge-neutral { background: #f8fafc; color: #64748b; border: 1px solid #e2e8f0; }
```

### Cards

```css
.card {
  background: white;
  border-radius: 0.75rem;
  padding: 1rem;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  border: 1px solid #e2e8f0;
  transition: all 0.2s;
}

.card:hover {
  box-shadow: 0 4px 6px rgba(0,0,0,0.1);
}
```

### Botões

```css
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0.5rem 1rem;
  border-radius: 0.5rem;
  font-size: 0.875rem;
  font-weight: 500;
  transition: all 0.2s;
  cursor: pointer;
}

.btn-primary { background: #1B3A5C; color: white; border: none; }
.btn-primary:hover { background: #172A45; }
.btn-secondary { background: white; color: #475569; border: 1px solid #cbd5e1; }
.btn-secondary:hover { background: #f8fafc; }
.btn-danger { background: #dc2626; color: white; border: none; }
.btn-danger:hover { background: #b91c1c; }
```

### Aplicação no Streamlit

```python
# Carregar CSS
with open('assets/style.css') as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Badge de risco
def badge_risco(sentimento, intensidade):
    if sentimento == 'NEGATIVO' and intensidade >= 4:
        return '<span class="badge badge-critical">🔴 Crítico</span>'
    elif sentimento == 'NEGATIVO' or intensidade >= 3:
        return '<span class="badge badge-warning">🟡 Atenção</span>'
    else:
        return '<span class="badge badge-success">🟢 Rotina</span>'
```

### Referências

- [Source: _bmad-output/planning-artifacts/epics.md#Story-2.7]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/DESIGN_Bruno.md#Colors]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/DESIGN_Bruno.md#Components]

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- `assets/style.css` (UPDATE — add cores, badges, cards, botões)
- `app/app.py` (UPDATE — apply CSS, implement componentes)
