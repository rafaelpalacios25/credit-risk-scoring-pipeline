from datetime import datetime
import pandas as pd
from sqlalchemy import text

def write_run_log(engine, run_id: str, run_ts: datetime, rows_total: int, rows_train: int, rows_test: int):
    sql = """
    INSERT INTO run_logs (run_id, run_ts, rows_total, rows_train, rows_test)
    VALUES (:run_id, :run_ts, :rows_total, :rows_train, :rows_test)
    ON CONFLICT (run_id) DO NOTHING;
    """

    with engine.begin() as conn:
        conn.execute(
            text(sql),
            {
                "run_id": run_id,
                "run_ts": run_ts,
                "rows_total": rows_total,
                "rows_train": rows_train,
                "rows_test": rows_test
            }
        )

def write_metrics(engine, run_id: str, metrics: dict):
    sql = """
    INSERT INTO model_metrics (run_id, metric_key, metric_value)
    VALUES (:run_id, :metric_key, :metric_value)
    ON CONFLICT (run_id, metric_key)
    DO UPDATE SET metric_value = EXCLUDED.metric_value;
    """

    rows = []

    if metrics.get("accuracy") is not None:
        rows.append({
            "run_id": run_id,
            "metric_key": "accuracy",
            "metric_value": float(metrics["accuracy"])
        })

    if metrics.get("roc_auc") is not None:
        rows.append({
            "run_id": run_id,
            "metric_key": "roc_auc",
            "metric_value": float(metrics["roc_auc"])
        })

    with engine.begin() as conn:
        for row in rows:
            conn.execute(text(sql), row)

def write_scoring(engine, run_id: str, scored_df: pd.DataFrame, scored_ts: datetime):

    df = scored_df.copy()

    df["run_id"] = run_id
    df["scored_ts"] = scored_ts

    df = df[["run_id", "cliente_id", "prob_mora", "segmento_riesgo", "mora_real", "scored_ts"]]

    df["cliente_id"] = df["cliente_id"].astype("int64")
    df["mora_real"] = df["mora_real"].astype("int64")

    df.to_sql("scoring_results", engine, if_exists="append", index=False)