import os
import mysql.connector
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

def conectar_banco():
    host = os.getenv("DB_HOST")
    usuario = os.getenv("DB_USER")
    senha = os.getenv("DB_PASSWORD")

    if not host or not usuario or senha is None:
        raise RuntimeError(
            "Configuração do banco incompleta. Confira DB_HOST, DB_USER e DB_PASSWORD no arquivo .env."
        )

    return mysql.connector.connect(
        host=host,
        user=usuario,
        password=senha,
        database="sistema_gym"
    )
