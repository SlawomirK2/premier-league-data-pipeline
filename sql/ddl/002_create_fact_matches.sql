CREATE TABLE IF NOT EXISTS gold.fact_matches (
    match_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    source_system VARCHAR(50) NOT NULL,
    source_match_id VARCHAR(100) NOT NULL,

    season_key INTEGER NOT NULL,
    match_date_key INTEGER NOT NULL,

    home_team_key INTEGER NOT NULL,
    away_team_key INTEGER NOT NULL,

    result_code CHAR(1) NOT NULL,

    home_goals SMALLINT NOT NULL,
    away_goals SMALLINT NOT NULL,

    CONSTRAINT uq_source_match
        UNIQUE (source_system, source_match_id),

    CONSTRAINT fk_match_season
        FOREIGN KEY (season_key)
        REFERENCES gold.dim_seasons(season_key),

    CONSTRAINT fk_match_date
        FOREIGN KEY (match_date_key)
        REFERENCES gold.dim_dates(date_key),

    CONSTRAINT fk_home_team
        FOREIGN KEY (home_team_key)
        REFERENCES gold.dim_teams(team_key),

    CONSTRAINT fk_away_team
        FOREIGN KEY (away_team_key)
        REFERENCES gold.dim_teams(team_key),

    CONSTRAINT fk_match_result
        FOREIGN KEY (result_code)
        REFERENCES gold.dim_match_results(result_code),

    CONSTRAINT chk_different_teams
        CHECK (home_team_key <> away_team_key),

    CONSTRAINT chk_home_goals
        CHECK (home_goals >= 0),

    CONSTRAINT chk_away_goals
        CHECK (away_goals >= 0)
);

CREATE INDEX IF NOT EXISTS idx_fact_matches_season
    ON gold.fact_matches(season_key);

CREATE INDEX IF NOT EXISTS idx_fact_matches_date
    ON gold.fact_matches(match_date_key);

CREATE INDEX IF NOT EXISTS idx_fact_matches_home_team
    ON gold.fact_matches(home_team_key);

CREATE INDEX IF NOT EXISTS idx_fact_matches_away_team
    ON gold.fact_matches(away_team_key);