import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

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
