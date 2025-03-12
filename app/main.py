from fastapi import FastAPI, HTTPException
from psycopg2 import OperationalError
from pydantic import BaseModel
from sqlalchemy import text
from db.db_conn import session
from utils.log_utils import logger

app = FastAPI()

@app.get("/health")
def health_check():
    logger.info("Health check called")
    try:
        session.execute(text("SELECT 1"))
        db_status = "Database is connected"
    except OperationalError:
        db_status = "Database connection failed"

    return {
        "status": "Server is alive!",
        "database_connection_status": db_status
    }

