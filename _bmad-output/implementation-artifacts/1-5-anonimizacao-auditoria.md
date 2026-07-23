# Story 1.5: Anonimização e Auditoria

Status: ready-for-dev

## Story

As a analista,
I want que dados sensíveis sejam anonimizados e que cada classificação tenha rastro de auditoria,
so that a plataforma esteja em conformidade com LGPD e permita rastreabilidade.

## Acceptance Criteria

1. **Given** um CSV com dados sensíveis (nomes, CPF, endereços)
   **When** o processamento é executado
   **Then** ocorre anonimização via NER básico (substituição de nomes próprios por [NOME], emails por [EMAIL])
   **And** o texto original anonimizado é salvo em coluna separada
   **And** o texto bruto nunca é persistido

2. **Given** uma manifestação é classificada
   **When** o processamento termina
   **Then** o CSV enriquecido inclui colunas: versao_modelo ("v1.0.0"), timestamp_processamento, hash_texto (SHA256 do texto original)
   **And** cada linha tem um identificador único rastreável até o CSV de entrada

## Tasks / Subtasks

- [ ] Implementar função de anonimização básica em `src/utils.py`
  - [ ] Substituir emails por [EMAIL]
  - [ ] Substituir números de CPF (11 dígitos) por [CPF]
  - [ ] Substituir padrões de telefone por [TELEFONE]
  - [ ] Substituir nomes próprios por [NOME] (via regex ou lista básica)
- [ ] Adicionar coluna `texto_anonimizado` ao CSV de saída
- [ ] Garantir que hash_texto referencia o texto ORIGINAL (não anonimizado)
- [ ] Testar com dados sensíveis

## Dev Notes

### Detalhes de Implementação

**Função de anonimização (adicionar a src/utils.py):**

```python
import re

def anonimizar_texto(texto):
    """Anonimiza dados sensíveis em um texto."""
    if not isinstance(texto, str):
        return texto
    
    # Substituir emails
    texto = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', texto)
    
    # Substituir CPF (11 dígitos consecutivos)
    texto = re.sub(r'\b\d{11}\b', '[CPF]', texto)
    
    # Substituir telefones (10-11 dígitos com DDD)
    texto = re.sub(r'\b\d{2}[-\s]?\d{4,5}[-\s]?\d{4}\b', '[TELEFONE]', texto)
    
    # Substituir números de processo (padrão comuns)
    texto = re.sub(r'\b\d{20}\b', '[PROCESSO]', texto)
    
    return texto
```

### Conformidade LGPD

- Texto original é anonimizado ANTES de qualquer processamento
- Hash do texto original é calculado para rastreabilidade
- Texto bruto NUNCA é persistido em disco após o processamento
- Coluna `texto_anonimizado` contém o texto já anonimizado

### Referências

- [Source: _bmad-output/planning-artifacts/epics.md#Story-1.5]
- [Source: _bmad-output/planning-artifacts/architecture/architecture-bmad-2026-07-21/ARCHITECTURE-SPINE-Bruno.md#AD-1]
- [Source: _bmad-output/planning-artifacts/prds/prd-bmad-2026-07-15/prd.md#NFR-06]

## Dev Agent Record

### Agent Model Used

{{agent_model_name_version}}

### Debug Log References

### Completion Notes List

### File List

- `src/utils.py` (UPDATE — add `anonimizar_texto`)
- `src/processamento.py` (UPDATE — apply anonimização)
