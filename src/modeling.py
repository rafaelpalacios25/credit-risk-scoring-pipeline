from dataclasses import asdict
from pathlib import Path
import json
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score

from .config import ModelConfig

ID_COL = "cliente_id"

FEATURE_COLS = [
    "edad",
    "ingreso_mensual",
    "ratio_deuda",
    "cuotas_atrasadas",
    "dias_ultimo_pago",
    "atraso_severo",
    "cliente_joven",
]

TARGET_COL = "mora_actual"


def train_and_score(df: pd.DataFrame, cfg: ModelConfig):
    # Guardar IDs para no perder trazabilidad
    ids = df[[ID_COL]].copy()

    # Variables predictoras
    X = df[FEATURE_COLS].copy()

    # Variable objetivo
    y = df[TARGET_COL].copy()

    # Separar entrenamiento y prueba, incluyendo IDs
    X_train, X_test, y_train, y_test, ids_train, ids_test = train_test_split(
        X,
        y,
        ids,
        test_size=cfg.test_size,
        random_state=cfg.random_state,
        stratify=y
    )

    # Pipeline del modelo
    pipe = Pipeline(steps=[
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000))
    ])

    # Entrenamiento
    pipe.fit(X_train, y_train)

    # Predicciones binarias
    preds = pipe.predict(X_test)

    # Probabilidad de clase 1 (moroso)
    proba = pipe.predict_proba(X_test)[:, 1]

    # Métricas
    metrics = {
        "accuracy": float(accuracy_score(y_test, preds)),
        "roc_auc": float(roc_auc_score(y_test, proba)) if len(set(y_test)) > 1 else None,
        "model_config": asdict(cfg),
        "features": FEATURE_COLS,
        "target": TARGET_COL,
        "rows_total": int(len(df)),
        "rows_train": int(len(X_train)),
        "rows_test": int(len(X_test)),
    }

    # DataFrame final de scoring
    scored_test = X_test.copy()
    scored_test[ID_COL] = ids_test[ID_COL].values
    scored_test["mora_real"] = y_test.values
    scored_test["prob_mora"] = proba

    return pipe, metrics, scored_test


def save_artifacts(
    pipe,
    metrics: dict,
    scored_df: pd.DataFrame,
    models_dir: Path,
    metrics_dir: Path,
    scored_dir: Path,
    run_id: str
):
    models_dir.mkdir(parents=True, exist_ok=True)
    metrics_dir.mkdir(parents=True, exist_ok=True)
    scored_dir.mkdir(parents=True, exist_ok=True)

    # Guardar modelo
    joblib.dump(pipe, models_dir / f"model_{run_id}.joblib")

    # Guardar métricas
    with open(metrics_dir / f"metrics_{run_id}.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)

    # Guardar scoring
    scored_df.to_csv(scored_dir / f"scored_{run_id}.csv", index=False)