import pandas as pd
import numpy as np

def build_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df = df.drop_duplicates()

    for col in ["edad", "ingreso_mensual", "total_compras", "cuotas_atrasadas", "dias_ultimo_pago"]:
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].median())

    df["ratio_deuda"] = df["total_compras"] / df["ingreso_mensual"]

    df["ratio_deuda"] = df["ratio_deuda"].replace([np.inf, -np.inf], np.nan)
    df["ratio_deuda"] = df["ratio_deuda"].fillna(df["ratio_deuda"].median())
    df["ratio_deuda"] = df["ratio_deuda"].clip(0, 50)

    df["cliente_joven"] = (df["edad"] < 25).astype(int)
    df["atraso_severo"] = (df["dias_ultimo_pago"] > 30).astype(int)

    return df