from app.database.base import Base
from app.database.connection import engine
from app.models import FuelPrice


def create_tables():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    create_tables()
    print("Tabelas criadas com sucesso!")