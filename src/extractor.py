import hashlib
import re
from pydantic import BaseModel, Field

NAO_CONSTA = "Não consta na peça analisada"


class ProcessoAnalise(BaseModel):
    numero_processo: str = Field(
        description="1) Número CNJ do processo (ex: 1036003-47.2018.8.26.0602)"
    )
    data_inicio: str = Field(
        description="1.1) Data de ajuizamento ou ano extraído do número CNJ"
    )
    regiao_comarca: str = Field(
        description="1.2) Comarca, Foro ou Região Judiciária (ex: Sorocaba, 15ª CJ)"
    )
    estado_atual: str = Field(
        description="2) Estado atual/resultado (ex: Sentença 1ª Instância - Parcial Procedência)"
    )
    partes_autoras: str = Field(
        description="3) Nome completo da(s) parte(s) autora(s)"
    )
    cargos_funcoes: str = Field(
        description="3.1) Cargo(s) ou função(ões) exercida(s) pelo servidor"
    )
    regime_juridico: str = Field(
        description="3.2) Servidor público estatutário, CLT ou Não consta na peça analisada"
    )
    advogados: str = Field(
        description="4) Nomes dos advogados citados ou 'Não consta na peça analisada'"
    )
    juiz_1_instancia: str = Field(
        description="5) Nome do Juiz(a) de Direito que assinou a sentença"
    )
    desembargadores: str = Field(
        description="6) Nomes dos desembargadores ou 'Não consta na peça analisada'"
    )
    procurador_municipal: str = Field(
        description="7) Nome do procurador municipal/estadual ou 'Não consta na peça analisada'"
    )
    perito_nomeado: str = Field(
        description="8) Nome do perito judicial nomeado ou 'Não consta na peça analisada'"
    )
    valor_pago_perito: str = Field(
        description="9) Valor dos honorários periciais ou 'Não consta na peça analisada'"
    )
    valor_sucumbencia: str = Field(
        description="10) Valor ou percentual da sucumbência fixada"
    )
    laudo_pericial_resultado: str = Field(
        description="11) Conclusão do laudo pericial (grau de insalubridade, periculosidade, aposentadoria especial/conversão de tempo)"
    )


def pseudonimizar_nome(nome: str) -> str:
    """Substitui o nome da parte autora por um identificador hash curto para conformidade LGPD."""
    if not nome or nome == NAO_CONSTA or "não consta" in nome.lower():
        return nome
    digest = hashlib.sha256(nome.encode("utf-8")).hexdigest()[:8].upper()
    return f"SERVIDOR_{digest}"


def _extrair_campo(texto: str, padroes: list[str]) -> str:
    """Tenta cada padrão de regex em ordem; retorna o primeiro match não vazio ou NAO_CONSTA."""
    for padrao in padroes:
        match = re.search(padrao, texto, re.IGNORECASE | re.DOTALL)
        if match:
            grupo = match.group(1) if match.groups() else match.group(0)
            valor = re.sub(r"\s+", " ", grupo).strip()
            if valor:
                return valor
    return NAO_CONSTA


PADROES: dict[str, list[str]] = {
    "numero_processo": [
        r"(\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4})",
    ],
    "data_inicio": [
        r"(\d{2}/\d{2}/\d{4})",
        r"Ano\s+(\d{4})",
    ],
    "regiao_comarca": [
        r"(?:Comarca\s+(?:de\s+)?|Foro\s+(?:de\s+)?|Região\s+Judiciária\s+(?:de\s+)?)(.+?)(?:\.|,|\n|$)",
        r"\b(Sorocaba)\b",
    ],
    "estado_atual": [
        r"(?:Sentença|Acórdão|Decisão)[^\n]{0,200}?(?:Procedência|Improcedência|Extinção|Julgo|Julgou)[^\n]{0,100}",
        r"(?:Sentença|Acórdão|Decisão)[^\n]{0,200}",
    ],
    "partes_autoras": [
        r"(?:Autor|Reclamante|Parte\s+Autora):\s*(.+?)(?:\.|,|\n|$)",
        r"(?:Nome\s+(?:do|da)?\s*(?:autor|reclamante)):\s*(.+?)(?:\.|,|\n|$)",
    ],
    "cargos_funcoes": [
        r"(?:Cargo|Função):\s*(.+?)(?:\.|,|\n|$)",
        r"(?:servidor|Servidor)\s*(?:de|da)?\s*(?:cargo|função):\s*(.+?)(?:\.|,|\n|$)",
    ],
    "regime_juridico": [
        r"(Estatut[aá]rio)",
        r"\b(CLT)\b",
    ],
    "advogados": [
        r"(?:Advogado|Advogados|OAB):\s*(.+?)(?:\.|,|\n|$)",
    ],
    "juiz_1_instancia": [
        r"(?:Juiz|Juiza|MM\.?\s+(?:Juiz|Juiza))[^\n:]{0,15}:\s*(.+?)(?:,\s|\n|$)",
        r"(?:Juiz|Juiza)\s+(?:de\s+Direito)?[^\n:]{0,15}:\s*(.+?)(?:,\s|\n|$)",
    ],
    "desembargadores": [
        r"(?:Desembargador|Desembargadora):\s*(.+?)(?:\.|,|\n|$)",
    ],
    "procurador_municipal": [
        r"(?:Procurador|Procuradora):\s*(.+?)(?:\.|,|\n|$)",
    ],
    "perito_nomeado": [
        r"(?:Perito|Perita)[^\n:]{0,15}:\s*(.+?)(?:,\s|\n|$)",
    ],
    "valor_pago_perito": [
        r"(?:Honor[aá]rios.*?(?:perito|pericial)|(?:perito|pericial).*?(?:valor|honor[aá]rio))[^\n]{0,100}?(R\$\s*[\d.,]+)",
        r"(R\$\s*[\d.,]+)\s*(?:perito|pericial|honor[aá]rio)",
    ],
    "valor_sucumbencia": [
        r"(?:Sucumbência|Sucumbencia)[^\n]{0,100}?(R\$\s*[\d.,]+|[\d.,]+%?|[\d,]+\s*%)",
        r"(?:Sucumbência|Sucumbencia):\s*(.+?)(?:\.|,|\n|$)",
    ],
    "laudo_pericial_resultado": [
        r"(?:Laudo|Pericial)[^\n]{0,200}?(?:insalubridade|periculosidade|aposentadoria especial|grau)[^\n]{0,100}",
        r"(insalubridade|periculosidade|aposentadoria especial)[^\n]{0,100}",
    ],
}


def extrair_dados_sentenca(
    texto_pdf: str,
    anonimizar: bool = True,
) -> ProcessoAnalise:
    """Extrai dados de uma sentença usando Regex determinística + validação Pydantic.

    Não depende de modelo externo nem de Ollama. Campos ausentes recebem
    exatamente "Não consta na peça analisada".
    """
    dados: dict[str, str] = {}
    for campo in ProcessoAnalise.model_fields:
        padroes = PADROES.get(campo, [])
        dados[campo] = _extrair_campo(texto_pdf, padroes)

    # Fallback: se numero_processo foi encontrado, extrai o ano CNJ para data_inicio
    if dados["numero_processo"] != NAO_CONSTA and dados["data_inicio"] == NAO_CONSTA:
        m = re.search(r"\.(\d{4})\.", dados["numero_processo"])
        if m:
            dados["data_inicio"] = f"Ano {m.group(1)} (via número CNJ)"

    analise = ProcessoAnalise(**dados)

    if anonimizar:
        analise.partes_autoras = pseudonimizar_nome(analise.partes_autoras)

    return analise