import logging
from datetime import datetime

from .config import build_paths, ModelConfig
from io_data import read_csv
from .validation import validate_schema, validate_rules
from .features import build_features
from .modeling import train_and_score, save_artifacts
from .reporting import add_risk_segment, executive_summary

def run():
    paths = build_paths()
    cfg = ModelConfig()
    run_id = datetime.now().strftime("%Y%m%d_%H%M$%S")

    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

    df = read_csv(paths.data_raw / "credito_clientes.csv")
    validate_schema(df)
    validate_rules(df)

    df_feat = build_features(df)
    model, metrics, scored = train_and_score(df_feat, cfg)

    scored = add_risk_segment(scored, cfg)
    summary = executive_summary(scored)

    save_artifacts(
        model, metrics, scored,
        models_dir=paths.models,
        metrics_dir=paths.metrics,
        scored_dir=paths.scored,
        run_id=run_id
    )

    summary_path = paths.metrics / f"summary_{run_id}.csv"
    summary.to_csv(summary_path, index=False)

    logging.info(f"Listo. run_id={run_id}")
    logging.info(f"Se guardó scored y summary en outputs/")

if __name__ == "__main__":
    run()