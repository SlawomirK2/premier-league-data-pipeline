-- 1. DIMENSION: SEASONS

CREATE TABLE IF NOT EXISTS gold.dim_seasons (
    season_id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    season_code     VARCHAR(4) NOT NULL UNIQUE,
    start_year      SMALLINT NOT NULL,
    end_year        SMALLINT NOT NULL,
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_season_years
        CHECK (end_year = start_year + 1)
);


-- 2. DIMENSION: TEAMS


CREATE TABLE IF NOT EXISTS gold.dim_teams (
    team_id         INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    team_name       VARCHAR(100) NOT NULL UNIQUE,
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);



-- 3. FACT: MATCHES
-- One row = one football match


CREATE TABLE IF NOT EXISTS gold.fact_matches (
    match_id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_name         VARCHAR(50) NOT NULL,
    source_match_key    VARCHAR(100) NOT NULL UNIQUE,

    season_id           INTEGER NOT NULL,
    match_date          DATE NOT NULL,

    home_team_id        INTEGER NOT NULL,
    away_team_id        INTEGER NOT NULL,

    home_goals          SMALLINT,
    away_goals          SMALLINT,
    full_time_result    CHAR(1),

    half_time_home_goals SMALLINT,
    half_time_away_goals SMALLINT,

    referee             VARCHAR(100),

    created_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_match_season
        FOREIGN KEY (season_id)
        REFERENCES gold.dim_seasons(season_id),

    CONSTRAINT fk_home_team
        FOREIGN KEY (home_team_id)
        REFERENCES gold.dim_teams(team_id),

    CONSTRAINT fk_away_team
        FOREIGN KEY (away_team_id)
        REFERENCES gold.dim_teams(team_id),

    CONSTRAINT chk_different_teams
        CHECK (home_team_id <> away_team_id),

    CONSTRAINT chk_home_goals
        CHECK (home_goals IS NULL OR home_goals >= 0),

    CONSTRAINT chk_away_goals
        CHECK (away_goals IS NULL OR away_goals >= 0),

    CONSTRAINT chk_match_result
        CHECK (full_time_result IS NULL OR full_time_result IN ('H', 'D', 'A'))
);



-- 4. FACT: TEAM MATCH STATISTICS
-- One row = one team's statistics in one match


CREATE TABLE IF NOT EXISTS gold.fact_team_match_stats (
    match_id            BIGINT NOT NULL,
    team_id             INTEGER NOT NULL,

    is_home             BOOLEAN NOT NULL,

    shots               SMALLINT,
    shots_on_target     SMALLINT,
    corners             SMALLINT,
    fouls               SMALLINT,
    yellow_cards        SMALLINT,
    red_cards           SMALLINT,

    created_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (match_id, team_id),

    CONSTRAINT fk_stats_match
        FOREIGN KEY (match_id)
        REFERENCES gold.fact_matches(match_id),

    CONSTRAINT fk_stats_team
        FOREIGN KEY (team_id)
        REFERENCES gold.dim_teams(team_id),

    CONSTRAINT chk_stats_nonnegative
        CHECK (
            (shots IS NULL OR shots >= 0)
            AND (shots_on_target IS NULL OR shots_on_target >= 0)
            AND (corners IS NULL OR corners >= 0)
            AND (fouls IS NULL OR fouls >= 0)
            AND (yellow_cards IS NULL OR yellow_cards >= 0)
            AND (red_cards IS NULL OR red_cards >= 0)
        )
);



-- 5. OPERATIONAL TABLE: ETL RUNS


CREATE TABLE IF NOT EXISTS ops.etl_runs (
    run_id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    dag_run_id          VARCHAR(250),
    source_name         VARCHAR(50) NOT NULL,
    season_code         VARCHAR(4),

    status              VARCHAR(20) NOT NULL,
    started_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at         TIMESTAMP,

    records_extracted   INTEGER DEFAULT 0,
    records_loaded      INTEGER DEFAULT 0,

    error_message       TEXT,

    CONSTRAINT chk_etl_status
        CHECK (status IN ('RUNNING', 'SUCCESS', 'FAILED'))
);



-- 6. INDEXES


CREATE INDEX IF NOT EXISTS idx_matches_date
    ON gold.fact_matches(match_date);

CREATE INDEX IF NOT EXISTS idx_matches_season
    ON gold.fact_matches(season_id);

CREATE INDEX IF NOT EXISTS idx_matches_home_team
    ON gold.fact_matches(home_team_id);

CREATE INDEX IF NOT EXISTS idx_matches_away_team
    ON gold.fact_matches(away_team_id);

CREATE INDEX IF NOT EXISTS idx_team_stats_team
    ON gold.fact_team_match_stats(team_id);

CREATE INDEX IF NOT EXISTS idx_etl_runs_started
    ON ops.etl_runs(started_at);