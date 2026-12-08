# Skill: Create Feature and Automated Tests (`create_feature_and_tests`)

## When to use
Use esta skill sempre que for solicitado implementar uma nova funcionalidade, extrator, leitor de documentos ou ajuste de pipeline em `src/`, garantindo que toda alteração de código seja acompanhada por testes automatizados correspondentes em `tests/`.

## Procedure
1. **Leitura de Governança:** Antes de propor ou editar qualquer arquivo, leia `AGENTS.md` e `docs/specs/project_spec.md` para confirmar o escopo, o contrato de dados e as restrições de privacidade.
2. **Planejamento Prévio:** Apresente um resumo curto dos arquivos que serão criados ou alterados em `src/` e `tests/` e aguarde aprovação antes de escrever código.
3. **Implementação Modular em `src/`:**
   - Utilize caminhos relativos (ex: `data/raw`, `data/processed`) e `pathlib.Path`.
   - Use tipagem estática (`typing` e esquemas `Pydantic`).
   - Garanta que a extração via IA utilize `temperature=0.0` e preencha `"Não consta na peça analisada"` sempre que uma informação não estiver explicitamente presente no texto.
   - Mantenha ativa por padrão a pseudonimização (`SHA-256` truncado) para o campo `partes_autoras`.
4. **Criação de Testes em `tests/`:**
   - Crie ou atualize o arquivo de teste correspondente em `tests/test_*.py` compatível com `pytest`.
   - Utilize exclusivamente **dados sintéticos e nomes fictícios** nos testes (nunca use dados reais de processos).
   - Cubra o caso principal (caminho feliz), o tratamento de campos ausentes (`"Não consta na peça analisada"`) e a validação de anonimização.
5. **Verificação de Qualidade:** Execute `pytest -v` e `ruff check src/ tests/` no terminal para confirmar que todos os testes passam e o código segue os padrões de estilo.

## Expected output
- Código modular, limpo e tipado dentro de `src/`.
- Suíte de testes unitários em `tests/` passando 100% no `pytest`.
- Relatório breve explicando o que foi implementado e o resultado da execução dos testes.

## Do not
- **Não** modifique `docs/specs/project_spec.md` ou `AGENTS.md` sem autorização explícita.
- **Não** utilize caminhos absolutos específicos da máquina local (ex: `/home/usuario/...`).
- **Não** insira dados reais, nomes de partes, números de processos reais ou arquivos PDF reais dentro de `tests/` ou nos commits do Git.
- **Não** adicione funcionalidades fora do escopo definido na especificação.
- **Não** infira ou invente valores jurídicos/financeiros ausentes na peça processual.