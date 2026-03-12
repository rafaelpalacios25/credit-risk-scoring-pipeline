import os
from sqlalchemy import create_engine
from dotenv import load_dotenv
from pathlib import Path

def get_engine():

    base_dir = Path(__file__).resolve().parents[1]

    env_path = base_dir / ".env"

    load_dotenv(env_path)

    db_url = os.getenv("DATABASE_URL")

    if not db_url:
        raise ValueError("DATABASE_URL no está definida en el archivo .env")

    engine = create_engine(db_url)

    return engine