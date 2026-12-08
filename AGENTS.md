# Regras do Agente de Desenvolvimento (AGENTS.md)

1. **Escopo:** Atuar apenas nos diretórios `src/` e `tests/`. Não modificar `docs/specs/project_spec.md` sem validação humana.
2. **Privacidade e LGPD:**
   - Nunca fazer commit de arquivos reais da pasta `data/`.
   - Manter a pseudonimização ativa (`anonimizar=True`) para os nomes das partes autoras na saída.
   - Os testes em `tests/` devem utilizar exclusivamente dados sintéticos e nomes fictícios.
3. **Integridade Jurídica:**
   - Extração determinística via Expressões Regulares (Regex) + Pydantic (sem dependência de modelo externo ou Ollama).
   - Campos não encontrados na peça processual devem receber exatamente `"Não consta na peça analisada"`. Nunca inferir ou inventar valores financeiros ou nomes.