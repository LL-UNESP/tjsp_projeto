from pathlib import Path
from typing import Dict, List
from pypdf import PdfReader


def ler_pdfs_pasta(diretorio: str = "data/raw") -> List[Dict[str, str]]:
    """Lê todos os arquivos PDF de sentenças/acórdãos do diretório informado."""
    pasta = Path(diretorio)
    if not pasta.exists():
        raise FileNotFoundError(f"Diretório não encontrado: {diretorio}")

    documentos = []
    for arquivo in sorted(pasta.glob("*.pdf")):
        leitor = PdfReader(str(arquivo))
        paginas_texto = []
        for pagina in leitor.pages:
            texto = pagina.extract_text()
            if texto:
                paginas_texto.append(texto)

        texto_completo = "\n".join(paginas_texto).strip()
        if texto_completo:
            documentos.append({
                "arquivo": arquivo.name,
                "texto_bruto": texto_completo,
            })

    return documentos