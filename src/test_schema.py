from db import get_engine
from db_schema import ensure_schema

engine = get_engine()

ensure_schema(engine)

print("Tablas creadas correctamente.")