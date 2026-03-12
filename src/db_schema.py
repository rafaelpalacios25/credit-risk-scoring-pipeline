from sqlalchemy import text

def ensure_schema(engine):
    ddl_run_logs = """
    CREATE TABLE IF NOT EXISTS run_logs (
        run_id TEXT PRIMARY KEY,
        run_ts TIMESTAMP NOT NULL,
        rows_total INT,
        rows_train INT,
        rows_test INT
    );
    """
    ddl_model_metrics = """
    CREATE TABLE IF NOT EXISTS model_metrics (
        run_id TEXT,
        metric_key TEXT,
        metric_value DOUBLE PRECISION,
        PRIMARY KEY (run_id, metric_key)
    );
    """

    ddl_scoring_results = """
    CREATE TABLE IF NOT EXISTS scoring_results (
        run_id TEXT,
        cliente_id BIGINT,
        prob_mora DOUBLE PRECISION,
        segmento_riesgo TEXT,
        mora_real INT,
        scored_ts TIMESTAMP,
        PRIMARY KEY (run_id, cliente_id)
    );
    """

    with engine.begin() as conn:
        conn.execute(text(ddl_run_logs))
        conn.execute(text(ddl_model_metrics))
        conn.execute(text(ddl_scoring_results))