CREATE TABLE IF NOT EXISTS ops.etl_runs (
    etl_run_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    pipeline_name VARCHAR(100) NOT NULL,
    source_name VARCHAR(100),
    season_name VARCHAR(9),

    status VARCHAR(20) NOT NULL,

    started_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at TIMESTAMP,

    rows_read INTEGER DEFAULT 0,
    rows_loaded INTEGER DEFAULT 0,

    error_message TEXT,

    CONSTRAINT chk_etl_status
        CHECK (status IN ('RUNNING', 'SUCCESS', 'FAILED')),

    CONSTRAINT chk_etl_rows
        CHECK (
            rows_read >= 0
            AND rows_loaded >= 0
        )
);