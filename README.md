# Analisador de Sentenças do TJ/SP — Servidores Públicos

Pipeline em Python para extração estruturada de informações jurídicas a partir de sentenças de 1ª instância (PDF) do Tribunal de Justiça de São Paulo (TJ/SP), focado em ações de insalubridade, periculosidade e aposentadoria especial.

## Como Executar

1. Ative o ambiente virtual e instale as dependências:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Coloque os arquivos `.pdf` das sentenças em `data/raw/`.

3. Execute o pipeline:
   ```bash
   python -m src.pipeline
   ```

4. Os resultados serão exportados para `data/processed/analise_tjsp_servidores.xlsx` e `data/processed/analise_tjsp_servidores.csv`.

## Estrutura

- `src/pdf_reader.py` — Leitura de PDFs via `pypdf`.
- `src/extractor.py` — Extração determinística via Regex + Pydantic (15 campos), pseudonimização SHA-256 de partes autoras.
- `src/pipeline.py` — Orquestração do pipeline e exportação Excel/CSV.
- `tests/test_extractor.py` — Testes unitários com dados sintéticos.
- `docs/specs/project_spec.md` — Especificação técnica e contrato de dados.