from datetime import datetime
import pandas as pd

from db import get_engine
from db_writer import write_run_log, write_metrics, write_scoring

engine = get_engine()

run_id = "test_run_001"
run_ts = datetime.now()

metrics = {
    "accuracy": 0.85,
    "roc_auc": 0.91
}

scored_df = pd.DataFrame({
    "cliente_id": [1, 2, 3],
    "prob_mora": [0.82, 0.45, 0.12],
    "segmento_riesgo": ["Alto", "Medio", "Bajo"],
    "mora_real": [1, 0, 0]
})

write_run_log(
    engine=engine,
    run_id=run_id,
    run_ts=run_ts,
    rows_total=50000,
    rows_train=35000,
    rows_test=15000
)

write_metrics(
    engine=engine,
    run_id=run_id,
    metrics=metrics
)

write_scoring(
    engine=engine,
    run_id=run_id,
    scored_df=scored_df,
    scored_ts=run_ts
)

print("Inserciones realizadas correctamente.")