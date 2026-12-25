
import pandas as pd
from decimal import Decimal, InvalidOperation


def transform_fuel_prices(df: pd.DataFrame) -> pd.DataFrame:
    """
    Transforma, limpa e padroniza os dados extraídos da ANP.
    """

    print("Iniciando transformação dos dados...")

    initial_count = len(df)

    # 1. Padronização dos nomes das colunas
    column_mapping = {
        "Regiao - Sigla": "region",
        "Estado - Sigla": "state",
        "Municipio": "city",
        "Revenda": "station_name",
        "CNPJ da Revenda": "cnpj",
        "Nome da Rua": "address",
        "Numero Rua": "address_number",
        "Complemento": "complement",
        "Bairro": "neighborhood",
        "Cep": "postal_code",
        "Produto": "fuel_type",
        "Data da Coleta": "collection_date",
        "Valor de Venda": "price",
        "Unidade de Medida": "unit",
        "Bandeira": "brand"
    }

    df = df.rename(columns=column_mapping)

    # 2. Seleção e organização das colunas
    columns = [
        "region", "state", "city", "station_name",
        "cnpj", "address", "address_number", "complement",
        "neighborhood", "postal_code", "fuel_type",
        "collection_date", "price", "unit", "brand"
    ]

    df = df[columns].copy()

    # 3. Limpeza dos campos de texto
    for column in columns:
        if column not in ["collection_date", "price"]:
            df[column] = df[column].apply(
                lambda x: str(x).strip() if pd.notna(x) else None
            )

    # 4. Conversão das datas
    df["collection_date"] = pd.to_datetime(
    df["collection_date"],
    format="%d/%m/%Y",
    errors="coerce"
).dt.date

    # 5. Conversão dos preços para Decimal
    def convert_price(value):
        if pd.isna(value):
            return None

        try:
            return Decimal(str(value).replace(",", "."))
        except (InvalidOperation, ValueError):
            return None

    df["price"] = df["price"].apply(convert_price)

   
    # 6. Diagnóstico e remoção de registros incompletos
    required_columns = [
        "state",
        "city",
        "station_name",
        "fuel_type",
        "collection_date",
        "price"
    ]

    print("\nValores ausentes por campo:")
    print(df[required_columns].isna().sum())

    missing_mask = df[required_columns].isna().any(axis=1)
    missing_count = int(missing_mask.sum())

    df = df.dropna(subset=required_columns)

    # 7. Remoção de preços inválidos
    invalid_price_count = int((df["price"] <= 0).sum())

    df = df[df["price"] > 0]

    # 8. Remoção de duplicidades
    duplicate_count = int(df.duplicated().sum())

    df = df.drop_duplicates()

    # 9. Reinicialização do índice
    df = df.reset_index(drop=True)

    # 10. Relatório detalhado
    final_count = len(df)
    removed_count = initial_count - final_count

    print("\nDiagnóstico da transformação:")
    print(f"Registros recebidos: {initial_count}")
    print(f"Registros sem campos obrigatórios: {missing_count}")
    print(f"Registros com preço inválido: {invalid_price_count}")
    print(f"Registros duplicados: {duplicate_count}")
    print(f"Registros removidos no total: {removed_count}")
    print(f"Registros válidos: {final_count}")

    print("\nTipos de dados:")
    print(df.dtypes)

    return df
