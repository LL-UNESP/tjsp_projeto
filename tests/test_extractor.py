import os
from unittest.mock import patch, MagicMock

import pytest

from src.extractor import (
    NAO_CONSTA,
    pseudonimizar_nome,
    extrair_dados_sentenca,
)
from src.pdf_reader import ler_pdfs_pasta
from src.pipeline import executar_pipeline


# ============================================================
# Testes de pseudonimização (LGPD)
# ============================================================

def test_pseudonimizacao_lgpd():
    nome = "Maria Amélia Fictícia"
    anon = pseudonimizar_nome(nome)
    assert anon.startswith("SERVIDOR_")
    assert "Maria" not in anon
    assert "Amélia" not in anon
    assert "Fictícia" not in anon


def test_pseudonimizacao_preserva_nao_consta():
    assert pseudonimizar_nome(NAO_CONSTA) == NAO_CONSTA


def test_pseudonimizacao_string_vazia():
    assert pseudonimizar_nome("") == ""


# ============================================================
# Testes de extração via Regex (extrair_dados_sentenca)
# ============================================================

TEXTO_SENTENCA_COMPLETA = """
Processo: 1036003-47.2018.8.26.0602
Comarca de Sorocaba
Sentença 1ª Instância - Parcial Procedência

Autor: João da Silva Fictício
Cargo: Enfermeiro
Regime Jurídico: Estatutário

Juiz de Direito: Dr. Juiz Fictício
Perito Judicial: Eng. Perito Teste

Honorários periciais: R$ 2.000,00
Sucumbência: 10%

Laudo pericial: insalubridade grau médio (20%)
"""


def test_extracao_processo():
    resultado = extrair_dados_sentenca(TEXTO_SENTENCA_COMPLETA, anonimizar=False)
    assert resultado.numero_processo == "1036003-47.2018.8.26.0602"


def test_extracao_comarca():
    resultado = extrair_dados_sentenca(TEXTO_SENTENCA_COMPLETA, anonimizar=False)
    assert "Sorocaba" in resultado.regiao_comarca


def test_extracao_juiz():
    resultado = extrair_dados_sentenca(TEXTO_SENTENCA_COMPLETA, anonimizar=False)
    assert "Juiz Fictício" in resultado.juiz_1_instancia


def test_extracao_perito():
    resultado = extrair_dados_sentenca(TEXTO_SENTENCA_COMPLETA, anonimizar=False)
    assert "Perito Teste" in resultado.perito_nomeado


def test_extracao_sucumbencia():
    resultado = extrair_dados_sentenca(TEXTO_SENTENCA_COMPLETA, anonimizar=False)
    assert "10" in resultado.valor_sucumbencia


def test_extracao_laudo():
    resultado = extrair_dados_sentenca(TEXTO_SENTENCA_COMPLETA, anonimizar=False)
    assert "insalubridade" in resultado.laudo_pericial_resultado.lower()


def test_campos_ausentes_nao_consta():
    texto = "Texto genérico sem informações jurídicas estruturadas."
    resultado = extrair_dados_sentenca(texto, anonimizar=False)
    assert resultado.advogados == NAO_CONSTA
    assert resultado.desembargadores == NAO_CONSTA
    assert resultado.procurador_municipal == NAO_CONSTA
    assert resultado.valor_pago_perito == NAO_CONSTA


def test_data_inicio_fallback_cnj():
    texto = "Processo 1000000-00.2025.8.26.0602."
    resultado = extrair_dados_sentenca(texto, anonimizar=False)
    assert "2025" in resultado.data_inicio


# ============================================================
# Testes de pseudonimização ativa por padrão
# ============================================================

def test_anonimizacao_ativa_por_padrao():
    texto = "Autor: João da Silva Fictício"
    resultado = extrair_dados_sentenca(texto, anonimizar=True)
    assert resultado.partes_autoras.startswith("SERVIDOR_")
    assert "João" not in resultado.partes_autoras


def test_anonimizacao_desativada():
    texto = "Autor: João da Silva Fictício"
    resultado = extrair_dados_sentenca(texto, anonimizar=False)
    assert resultado.partes_autoras == "João da Silva Fictício"


# ============================================================
# Testes de leitura de PDFs (pdf_reader) com tmp_path
# ============================================================

def test_ler_pdfs_pasta_vazio(tmp_path):
    documentos = ler_pdfs_pasta(str(tmp_path))
    assert documentos == []


def test_ler_pdfs_pasta_nao_existe():
    with pytest.raises(FileNotFoundError):
        ler_pdfs_pasta("caminho/inexistente")


# ============================================================
# Testes de pipeline com tmp_path
# ============================================================

def test_pipeline_sem_pdfs(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/processed", exist_ok=True)
    documentos = ler_pdfs_pasta("data/raw")
    assert documentos == []
    executar_pipeline(anonimizar=True)
    captured = capsys.readouterr()
    assert "Nenhum PDF encontrado" in captured.out


def test_pipeline_com_pdf_ficticio(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/processed", exist_ok=True)

    pdf_path = tmp_path / "data" / "raw" / "sentenca_ficticia.pdf"
    pdf_path.write_text("conteudo falso")

    mock_page = MagicMock()
    mock_page.extract_text.return_value = """
    Processo: 1000000-00.2025.8.26.0602
    Comarca de Sorocaba
    Sentença 1ª Instância - Parcial Procedência
    Autor: João da Silva Fictício
    """

    mock_reader = MagicMock()
    mock_reader.pages = [mock_page]

    with patch("src.pdf_reader.PdfReader", return_value=mock_reader):
        executar_pipeline(anonimizar=True)

    xlsx_path = tmp_path / "data" / "processed" / "analise_tjsp_servidores.xlsx"
    csv_path = tmp_path / "data" / "processed" / "analise_tjsp_servidores.csv"
    assert xlsx_path.exists()
    assert csv_path.exists()