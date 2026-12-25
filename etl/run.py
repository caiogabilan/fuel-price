
from etl.extract import extract_fuel_prices
from etl.transform import transform_fuel_prices
from etl.load import load_fuel_prices


def run_etl():
    print("\n========== ETL ANP ==========\n")

    # 1. Extração
    df = extract_fuel_prices()

    # 2. Transformação
    df = transform_fuel_prices(df)

    # 3. Carregamento
    load_fuel_prices(df)

    print("\n========== ETL FINALIZADO ==========\n")


if __name__ == "__main__":
    run_etl()
