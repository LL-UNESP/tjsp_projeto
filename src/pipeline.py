from pathlib import Path
import pandas as pd
from src.pdf_reader import ler_pdfs_pasta
from src.extractor import extrair_dados_sentenca


def executar_pipeline(anonimizar: bool = True) -> None:
    print("1. Lendo sentenças em PDF de data/raw/...")
    documentos = ler_pdfs_pasta("data/raw")

    if not documentos:
        print("Nenhum PDF encontrado em data/raw/. Adicione arquivos e tente novamente.")
        return

    resultados = []
    for idx, doc in enumerate(documentos, start=1):
        print(f"2. Processando ({idx}/{len(documentos)}): {doc['arquivo']}...")
        analise = extrair_dados_sentenca(doc["texto_bruto"], anonimizar=anonimizar)
        registro = {"arquivo_origem": doc["arquivo"], **analise.model_dump()}
        resultados.append(registro)

    df = pd.DataFrame(resultados)
    Path("data/processed").mkdir(parents=True, exist_ok=True)

    caminho_xlsx = "data/processed/analise_tjsp_servidores.xlsx"
    caminho_csv = "data/processed/analise_tjsp_servidores.csv"

    df.to_excel(caminho_xlsx, index=False)
    df.to_csv(caminho_csv, index=False, sep=";", encoding="utf-8-sig")
    print(f"3. Concluído! {len(resultados)} processo(s) salvo(s) em:\n   - {caminho_xlsx}\n   - {caminho_csv}")


if __name__ == "__main__":
    executar_pipeline(anonimizar=True)