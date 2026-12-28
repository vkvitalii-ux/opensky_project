import os
from dotenv import  load_dotenv

load_dotenv()


def get_db_params() -> dict:
    """Возвращает словарь с параметрами подключения к базе данных."""
    return {
        "host": os.getenv("DB_HOST", "localhost"),
        "database": os.getenv("DB_NAME", "skypro_db"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", ""),
    }


