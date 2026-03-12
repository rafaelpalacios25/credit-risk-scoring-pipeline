import logging
from datetime import datetime

from .config import build_paths, ModelConfig
from .io_data import read_csv
from .validation import validate_schema, validate_rules
from .features import build_features
from .modeling import train_and_score, save_artifacts
from .reporting import add_risk_segment, executive_summary

from .db import get_engine
from .db_schema import ensure_schema
from .db_writer import write_run_log, write_metrics, write_scoring
from .notifications import send_email_from_env


def run():
    paths = build_paths()
    cfg = ModelConfig()

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_ts = datetime.now()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

    print("Pipeline iniciado")
    print("run_id:", run_id)

    # 1) Conectar a BD
    engine = get_engine()
    ensure_schema(engine)
    print("Conexión a base de datos OK")

    # 2) Leer datos
    df = read_csv(paths.data_raw / "creditos_clientes.csv")
    print("Filas leídas:", len(df))

    # 3) Validaciones
    validate_schema(df)
    validate_rules(df)
    print("Validaciones OK")

    # 4) Features
    df_feat = build_features(df)
    print("Features creados")

    # 5) Modelo
    model, metrics, scored = train_and_score(df_feat, cfg)
    print("Modelo entrenado")

    # 6) Segmentación y resumen
    scored = add_risk_segment(scored, cfg)
    summary = executive_summary(scored)
    print("Segmentación creada")

    # 7) Guardar artefactos
    save_artifacts(
        model,
        metrics,
        scored,
        models_dir=paths.models,
        metrics_dir=paths.metrics,
        scored_dir=paths.scored,
        run_id=run_id
    )

    summary_path = paths.metrics / f"summary_{run_id}.csv"
    summary.to_csv(summary_path, index=False)

    scored_path = paths.scored / f"scored_{run_id}.csv"

    print("Archivos guardados")

    # 8) Insertar en PostgreSQL
    write_run_log(
        engine,
        run_id,
        run_ts,
        metrics["rows_total"],
        metrics["rows_train"],
        metrics["rows_test"]
    )

    write_metrics(engine, run_id, metrics)

    write_scoring(
        engine,
        run_id,
        scored[["cliente_id", "prob_mora", "segmento_riesgo", "mora_real"]],
        run_ts
    )

    print("Datos guardados en PostgreSQL")

    # 9) Enviar correo de éxito
    body = (
        f"Pipeline ejecutado correctamente.\n\n"
        f"run_id: {run_id}\n"
        f"rows_total: {metrics['rows_total']}\n"
        f"rows_train: {metrics['rows_train']}\n"
        f"rows_test: {metrics['rows_test']}\n"
        f"accuracy: {metrics['accuracy']:.4f}\n"
        f"roc_auc: {metrics['roc_auc']}\n"
    )

    send_email_from_env(
        subject="Pipeline Morosidad - OK",
        body=body,
        attachments=[scored_path, summary_path]
    )

    print("Correo enviado")
    print("Pipeline terminado correctamente")


if __name__ == "__main__":
    try:
        run()
    except Exception as e:
        try:
            send_email_from_env(
                subject="Pipeline Morosidad - ERROR",
                body=f"Ocurrió un error en el pipeline:\n\n{repr(e)}",
                attachments=[]
            )
        except Exception:
            pass
        raise