import pandas as pd

REQUIRED_COLUMNS = {
    "cliente_id",
    "edad",
    "ingreso_mensual",
    "total_compras",
    "cuotas_atrasadas",
    "dias_ultimo_pago",
    "mora_actual",
}

def validate_schema(df: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Faltan columnas requeridas: {sorted(missing)}")


def validate_rules(df: pd.DataFrame) -> None:
    if(df["edad"] <= 0).any():
        raise ValueError("Hay edades <= 0.")
    if(df["ingreso_mensual"] <= 0).any():
        raise ValueError("Hay ingresos <= 0. Definir tratamiento.")
    if(df["mora_actual"].isin([0, 1]) == False).any():
        raise ValueError("mora_actual tiene valores distintos a 0/1.")
    