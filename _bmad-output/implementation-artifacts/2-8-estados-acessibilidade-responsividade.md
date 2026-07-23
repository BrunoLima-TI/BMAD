# Story 2.8: Estados, Acessibilidade e Responsividade

Status: ready-for-dev

## Story

As a usuário,
I want que a aplicação seja acessível, responsiva e tenha feedback visual em todos os estados,
so that eu possa usar em diferentes dispositivos com confiança.

## Acceptance Criteria

1. **Given** a aplicação está carregando dados
   **When** há latência
   **Then** skeleton cards (linhas cinza pulsando) são exibidos durante o carregamento

2. **Given** um erro ocorre no carregamento
   **When** a falha é detectada
   **Then** exibe card vermelho com mensagem "Não foi possível carregar. Tente novamente." + botão de retry

3. **Given** dados estão desatualizados (>5 min)
   **When** o dashboard está visível
   **Then** exibe badge "Dados das {hora}" + botão "Atualizar"

4. **Given** a aplicação é usada por teclado
   **When** o usuário navega com Tab
   **Then** todos os elementos interativos recebem foco visível (ring azul)
   **And** Escape fecha painel lateral
   **And** Enter/Space ativa botões

5. **Given** a tela é redimensionada
   **When** largura < 1024px
   **Then** layout adapta para mobile: cards empilhados, filtros verticais, botões full-width
   **And** tabelas têm scroll horizontal
   **And** painel lateral ocupa tela cheia

6. **Given** uma ação é concluída com sucesso
   **When** o feedback é exibido
   **Then** toast com badge verde "Feito!" + mensagem clara é mostrado

## Tasks / Subtasks

- [ ] Implementar estados de loading (skeleton cards)
- [ ] Implementar estado de erro (card vermelho + retry)
- [ ] Implementar estado vazio (mensagem + CTA)
- [ ] Implementar estado STALE (badge + atualizar)
- [ ] Implementar acessibilidade (foco visível, ARIA, navegação teclado)
- [ ] Implementar responsividade (breakpoints CSS)
- [ ] Implementar toast de feedback

## Dev Notes

### Estados de Loading

```python
def skeleton_loader(n=3):
    """Exibe skeleton cards durante carregamento."""
    for i in range(n):
        st.markdown("""
        <div class="card" style="animation: pulse 1.5s ease-in-out infinite;">
            <div style="background: #e2e8f0; height: 20px; width: 60%; margin-bottom: 8px; border-radius: 4px;"></div>
            <div style="background: #e2e8f0; height: 16px; width: 100%; margin-bottom: 8px; border-radius: 4px;"></div>
            <div style="background: #e2e8f0; height: 16px; width: 80%; border-radius: 4px;"></div>
        </div>
        """, unsafe_allow_html=True)

# CSS para animação
css = """
@keyframes pulse {
    0% { opacity: 1; }
    50% { opacity: 0.5; }
    100% { opacity: 1; }
}
"""
```

### Estado de Erro

```python
def estado_erro(mensagem="Não foi possível carregar os dados."):
    st.markdown(f"""
    <div class="card" style="background: #fef2f2; border-color: #fecaca;">
        <div style="color: #dc2626; font-weight: 500; margin-bottom: 8px;">⚠️ {mensagem}</div>
        <button class="btn btn-secondary" onclick="location.reload()">Tentar novamente</button>
    </div>
    """, unsafe_allow_html=True)
```

### Estado Vazio

```python
def estado_vazio(mensagem="Nenhuma manifestação encontrada."):
    st.markdown(f"""
    <div style="text-align: center; padding: 3rem; color: #94a3b8;">
        <div style="font-size: 3rem; margin-bottom: 1rem;">📊</div>
        <h3>{mensagem}</h3>
        <p>Faça upload de um CSV para começar.</p>
    </div>
    """, unsafe_allow_html=True)
```

### Acessibilidade

```css
/* Foco visível */
*:focus-visible {
    outline: 2px solid #1B3A5C;
    outline-offset: 2px;
}

/* Navegação por teclado */
kbd {
    background: #e2e8f0;
    padding: 0.125rem 0.375rem;
    border-radius: 0.25rem;
    font-size: 0.75rem;
}
```

### Responsividade

```css
/* Desktop */
@media (min-width: 1280px) {
    .grid-cols-4 { display: grid; grid-template-columns: repeat(4, 1fr); }
}

/* Tablet */
@media (max-width: 1279px) and (min-width: 1024px) {
    .grid-cols-4 { display: grid; grid-template-columns: repeat(2, 1fr); }
}

/* Mobile */
@media (max-width: 1023px) {
    .grid-cols-4 { display: grid; grid-template-columns: 1fr; }
    .table-container { overflow-x: auto; }
    .btn { width: 100%; }
}
```

### Referências

- [Source: _bmad-output/planning-artifacts/epics.md#Story-2.8]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/EXPERIENCE_Bruno.md#State-Patterns]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/EXPERIENCE_Bruno.md#Accessibility-Floor]
- [Source: _bmad-output/planning-artifacts/ux-designs/ux-bmad-2026-07-21/EXPERIENCE_Bruno.md#Responsive-&-Platform]

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- `assets/style.css` (UPDATE — add estados, acessibilidade, responsividade)
- `app/app.py` (UPDATE — implementar estados)
