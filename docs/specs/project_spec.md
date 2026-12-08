# Especificação do Projeto: Extrator Jurídico TJ/SP (Servidores Públicos)

## 1. Objetivo
Automatizar a leitura de sentenças públicas de 1ª instância (e acórdãos) do TJ/SP em formato PDF, extraindo 15 variáveis estruturadas referentes a ações de insalubridade, periculosidade e aposentadoria especial de servidores públicos.

## 2. Entradas
- Arquivos `.pdf` depositados em `data/raw/` (ex: sentenças da Comarca de Sorocaba / 10ª RAJ e 15ª Circunscrição).

## 3. Processamento
1. Leitura e limpeza do texto das páginas do PDF via `pypdf`.
2. Extração estruturada determinística via Expressões Regulares (Regex) em Python puro, validada por esquema `Pydantic` (sem dependência de modelo externo ou Ollama).
3. Pseudonimização determinística (SHA-256 truncado) do nome da parte autora para conformidade com a LGPD.

## 4. Saídas
- Planilha Excel (`data/processed/analise_tjsp_servidores.xlsx`) e CSV contendo os 15 campos estruturados.

## 5. Limitações Conhecidas e Tratamento de Erros
- **Granularidade da Peça Processual:** Sentenças de 1ª instância contêm o juiz, o perito, o cargo, o resultado do laudo e a sucumbência, mas frequentemente omitem advogados, procuradores e o valor exato pago ao perito (que constam na autuação ou decisão de saneamento). Nesses casos, o sistema registra `"Não consta na peça analisada"`.
- **Extração por Regex:** Campos que não puderem ser identificados por padrões de texto no PDF receberão `"Não consta na peça analisada"`. Não há inferência ou invento de valores.