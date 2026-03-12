import pandas as pd
from .config import ModelConfig

def add_risk_segment(scored_df: pd.DataFrame, cfg: ModelConfig) -> pd.DataFrame:
    df = scored_df.copy()

    def seg(p: float) -> str:
        if p < cfg.thr_low:
            return "Bajo"
        if p >= cfg.thr_high:
            return "Alto"
        return "Medio"
    
    df["segmento_riesgo"] = df["prob_mora"].apply(seg)
    return df

def executive_summary(scored_df: pd.DataFrame) -> pd.DataFrame:
    return (
        scored_df.groupby("segmento_riesgo")
        .agg(
            clientes=("segmento_riesgo", "count"),
            prob_prom=("prob_mora", "mean"),
            mora_real_prom=("mora_real", "mean"),
        )
        .reset_index()
        .sort_values("prob_prom", ascending=False)
    )
