
import logging

from fastapi import FastAPI, HTTPException
from app.database.connection import check_database_connection

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Fuel Price API",
    description="API para consulta e análise de preços de combustíveis no Brasil.",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Fuel Price API",
        "status": "online"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/health/database")
def database_health():
    try:
        check_database_connection()
        return {
            "database": "connected",
            "status": "healthy"
        }
    except Exception:
        logger.exception("Erro ao conectar com PostgreSQL")
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
