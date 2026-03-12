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


def run():

    # Construye rutas del proyecto
    paths = build_paths()

    # Configuración del modelo
    cfg = ModelConfig()

    # ID único de la corrida
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Fecha de ejecución
    run_ts = datetime.now()

    logging.basicConfig(level=logging.INFO)

    print("Pipeline iniciado")
    print("run_id:", run_id)

    # Conectar a PostgreSQL
    engine = get_engine()

    # Crear tablas si no existen
    ensure_schema(engine)

    print("Conexión a base de datos OK")

    # Leer datos
    df = read_csv(paths.data_raw / "creditos_clientes.csv")

    print("Filas leídas:", len(df))

    # Validar estructura
    validate_schema(df)

    # Validar reglas de negocio
    validate_rules(df)

    print("Validaciones OK")

    # Crear features
    df_feat = build_features(df)

    print("Features creados")

    # Entrenar modelo
    model, metrics, scored = train_and_score(df_feat, cfg)

    print("Modelo entrenado")

    # Crear segmentos de riesgo
    scored = add_risk_segment(scored, cfg)

    # Crear resumen ejecutivo
    summary = executive_summary(scored)

    print("Segmentación creada")

    # Guardar archivos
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

    print("Archivos guardados")

    # Insertar información en PostgreSQL

    write_run_log(
        engine,
        run_id,
        run_ts,
        metrics["rows_total"],
        metrics["rows_train"],
        metrics["rows_test"]
    )

    write_metrics(
        engine,
        run_id,
        metrics
    )

    write_scoring(
        engine,
        run_id,
        scored[["cliente_id", "prob_mora", "segmento_riesgo", "mora_real"]],
        run_ts
    )

    print("Datos guardados en PostgreSQL")

    print("Pipeline terminado correctamente")


if __name__ == "__main__":
    run()