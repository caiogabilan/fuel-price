
from pathlib import Path

import pandas as pd


def extract_fuel_prices() -> pd.DataFrame:
    """
    Lê o arquivo CSV de preços de combustíveis disponibilizado pela ANP.
    """

    file_path = Path(__file__).resolve().parent / "anp_sample.csv"

    if not file_path.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {file_path}"
        )

    df = pd.read_csv(
        file_path,
        sep=";",
        encoding="utf-8-sig",
        dtype=str
    )

    required_columns = [
        "Estado - Sigla",
        "Municipio",
        "Revenda",
        "CNPJ da Revenda",
        "Produto",
        "Data da Coleta",
        "Valor de Venda",
        "Unidade de Medida",
        "Bandeira"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Colunas obrigatórias ausentes: {missing_columns}"
        )

    print(f"Extração concluída: {len(df)} registros encontrados.")

    return df
