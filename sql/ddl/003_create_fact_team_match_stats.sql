CREATE TABLE IF NOT EXISTS gold.fact_team_match_stats (
    match_key BIGINT NOT NULL,
    team_key INTEGER NOT NULL,
    opponent_team_key INTEGER NOT NULL,

    is_home BOOLEAN NOT NULL,

    goals_scored SMALLINT NOT NULL,
    goals_conceded SMALLINT NOT NULL,

    shots SMALLINT,
    shots_on_target SMALLINT,
    corners SMALLINT,
    fouls SMALLINT,
    yellow_cards SMALLINT,
    red_cards SMALLINT,

    CONSTRAINT pk_team_match_stats
        PRIMARY KEY (match_key, team_key),

    CONSTRAINT fk_stats_match
        FOREIGN KEY (match_key)
        REFERENCES gold.fact_matches(match_key),

    CONSTRAINT fk_stats_team
        FOREIGN KEY (team_key)
        REFERENCES gold.dim_teams(team_key),

    CONSTRAINT fk_stats_opponent
        FOREIGN KEY (opponent_team_key)
        REFERENCES gold.dim_teams(team_key),

    CONSTRAINT chk_different_stats_teams
        CHECK (team_key <> opponent_team_key),

    CONSTRAINT chk_stats_goals
        CHECK (goals_scored >= 0 AND goals_conceded >= 0),

    CONSTRAINT chk_stats_shots
        CHECK (shots IS NULL OR shots >= 0),

    CONSTRAINT chk_stats_shots_target
        CHECK (shots_on_target IS NULL OR shots_on_target >= 0),

    CONSTRAINT chk_stats_corners
        CHECK (corners IS NULL OR corners >= 0),

    CONSTRAINT chk_stats_fouls
        CHECK (fouls IS NULL OR fouls >= 0),

    CONSTRAINT chk_stats_yellow_cards
        CHECK (yellow_cards IS NULL OR yellow_cards >= 0),

    CONSTRAINT chk_stats_red_cards
        CHECK (red_cards IS NULL OR red_cards >= 0),

    CONSTRAINT chk_shots_on_target
        CHECK (
            shots_on_target IS NULL
            OR shots IS NULL
            OR shots_on_target <= shots
        )
);

CREATE INDEX IF NOT EXISTS idx_team_match_stats_team
    ON gold.fact_team_match_stats(team_key);