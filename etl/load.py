
from sqlalchemy.orm import Session

from app.database.connection import engine
from app.models.fuel_price import FuelPrice


def load_fuel_prices(df):
    """
    Carrega os preços de combustíveis no PostgreSQL.
    Preserva as informações completas das revendas.
    """

    print("Iniciando carregamento no PostgreSQL...")

    columns = [
        "region",
        "state",
        "city",
        "station_name",
        "cnpj",
        "address",
        "address_number",
        "complement",
        "neighborhood",
        "postal_code",
        "fuel_type",
        "collection_date",
        "price",
        "unit",
        "brand"
    ]

    records = df[columns].to_dict(orient="records")

    with Session(engine) as session:
        try:
            objects = [
                FuelPrice(**record)
                for record in records
            ]

            session.add_all(objects)
            session.commit()

            print(f"Carregamento concluído: {len(objects)} registros inseridos.")

        except Exception:
            session.rollback()
            raise
