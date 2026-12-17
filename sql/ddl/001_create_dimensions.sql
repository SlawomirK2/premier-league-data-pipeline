CREATE TABLE IF NOT EXISTS gold.dim_seasons (
    season_key INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    season_name VARCHAR(9) NOT NULL UNIQUE,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,

    CONSTRAINT chk_season_dates
        CHECK (end_date > start_date)
);

CREATE TABLE IF NOT EXISTS gold.dim_teams (
    team_key INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    team_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS gold.dim_dates (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year_number SMALLINT NOT NULL,
    month_number SMALLINT NOT NULL,
    day_number SMALLINT NOT NULL,
    day_of_week SMALLINT NOT NULL,

    CONSTRAINT chk_date_key
        CHECK (date_key BETWEEN 19000101 AND 21001231),

    CONSTRAINT chk_month
        CHECK (month_number BETWEEN 1 AND 12),

    CONSTRAINT chk_day
        CHECK (day_number BETWEEN 1 AND 31),

    CONSTRAINT chk_weekday
        CHECK (day_of_week BETWEEN 1 AND 7)
);

CREATE TABLE IF NOT EXISTS gold.dim_match_results (
    result_code CHAR(1) PRIMARY KEY,
    result_name VARCHAR(30) NOT NULL,
    result_name_pl VARCHAR(30) NOT NULL,

    CONSTRAINT chk_result_code
        CHECK (result_code IN ('H', 'D', 'A'))
);