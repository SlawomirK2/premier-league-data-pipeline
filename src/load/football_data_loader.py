import os
import pandas as pd
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text


# Find the project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")


def get_database_engine():
    """Create a SQLAlchemy engine for PostgreSQL."""

    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT")
    db_name = os.getenv("DB_NAME")
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")

    required_variables = {
        "DB_HOST": db_host,
        "DB_PORT": db_port,
        "DB_NAME": db_name,
        "DB_USER": db_user,
        "DB_PASSWORD": db_password,
    }

    missing_variables = [
        name for name, value in required_variables.items()
        if not value
    ]

    if missing_variables:
        raise ValueError(
            f"Missing database configuration: {', '.join(missing_variables)}"
        )

    database_url = (
        f"postgresql+psycopg://{db_user}:{db_password}"
        f"@{db_host}:{db_port}/{db_name}"
    )

    return create_engine(database_url)


def test_database_connection():
    """Check whether PostgreSQL connection works."""

    engine = get_database_engine()

    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        print(f"Database connection successful: {result.scalar()}")

def get_or_create_season(connection, season_code, start_year, end_year):
    """Add a season if missing and return its ID."""

    connection.execute(
        text("""
            INSERT INTO gold.dim_seasons (
                season_code, start_year, end_year, created_at
            )
            VALUES (
                :season_code, :start_year, :end_year, CURRENT_TIMESTAMP
            )
            ON CONFLICT (season_code) DO NOTHING
        """),
        {
            "season_code": season_code,
            "start_year": start_year,
            "end_year": end_year,
        },
    )

    result = connection.execute(
        text("""
            SELECT season_id
            FROM gold.dim_seasons
            WHERE season_code = :season_code
        """),
        {"season_code": season_code},
    )

    return result.scalar_one()

def load_teams(connection, matches):
    """Add unique teams and return their IDs."""

    teams = pd.concat(
        [matches["home_team"], matches["away_team"]]
    ).dropna().unique()

    for team in teams:
        connection.execute(
            text("""
                INSERT INTO gold.dim_teams (team_name, created_at)
                VALUES (:team_name, CURRENT_TIMESTAMP)
                ON CONFLICT (team_name) DO NOTHING
            """),
            {"team_name": team},
        )

    result = connection.execute(
        text("""
            SELECT team_name, team_id
            FROM gold.dim_teams
        """)
    )

    return dict(result.all())

def load_dates(connection, matches):
    """Add unique match dates to dim_dates."""

    dates = pd.to_datetime(
        matches["match_date"],
        errors="raise"
    ).drop_duplicates()

    for match_date in dates:
        date_key = int(match_date.strftime("%Y%m%d"))

        connection.execute(
            text("""
                INSERT INTO gold.dim_dates (
                    date_key,
                    full_date,
                    year_number,
                    month_number,
                    day_number,
                    day_of_week
                )
                VALUES (
                    :date_key,
                    :full_date,
                    :year_number,
                    :month_number,
                    :day_number,
                    :day_of_week
                )
                ON CONFLICT (full_date) DO NOTHING
            """),
            {
                "date_key": date_key,
                "full_date": match_date.date(),
                "year_number": match_date.year,
                "month_number": match_date.month,
                "day_number": match_date.day,
                "day_of_week": match_date.isoweekday(),
            },
        )

    result = connection.execute(
        text("""
            SELECT COUNT(*)
            FROM gold.dim_dates
        """)
    )

    return result.scalar_one()

def load_match_results(connection):
    """Load H/D/A lookup values into dim_match_results."""

    results = [
        ("H", "Home Win", "Wygrana gospodarzy"),
        ("D", "Draw", "Remis"),
        ("A", "Away Win", "Wygrana gości"),
    ]

    for code, name, name_pl in results:
        connection.execute(
            text("""
                INSERT INTO gold.dim_match_results (
                    result_code,
                    result_name,
                    result_name_pl
                )
                VALUES (
                    :result_code,
                    :result_name,
                    :result_name_pl
                )
                ON CONFLICT (result_code) DO NOTHING
            """),
            {
                "result_code": code,
                "result_name": name,
                "result_name_pl": name_pl,
            },
        )


def clean_value(value):
    """Convert pandas/numpy values into values accepted by PostgreSQL."""

    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        return value.item()

    return value


def load_fact_matches(connection, matches, season_id, team_ids):
    """Load match-level records into gold.fact_matches."""

    loaded_count = 0

    for _, row in matches.iterrows():
        match_date = pd.to_datetime(row["match_date"]).date()

        home_team = row["home_team"]
        away_team = row["away_team"]

        source_match_key = (
            f"football_data:2425:{match_date}:"
            f"{home_team}:{away_team}"
        )

        result = connection.execute(
            text("""
                INSERT INTO gold.fact_matches (
                    source_name,
                    source_match_key,
                    season_id,
                    match_date,
                    home_team_id,
                    away_team_id,
                    home_goals,
                    away_goals,
                    full_time_result,
                    half_time_home_goals,
                    half_time_away_goals,
                    referee,
                    created_at,
                    updated_at
                )
                VALUES (
                    'football_data',
                    :source_match_key,
                    :season_id,
                    :match_date,
                    :home_team_id,
                    :away_team_id,
                    :home_goals,
                    :away_goals,
                    :full_time_result,
                    :half_time_home_goals,
                    :half_time_away_goals,
                    :referee,
                    CURRENT_TIMESTAMP,
                    CURRENT_TIMESTAMP
                )
                ON CONFLICT (source_match_key) DO NOTHING
                RETURNING match_id
            """),
            {
                "source_match_key": source_match_key,
                "season_id": season_id,
                "match_date": match_date,
                "home_team_id": team_ids[home_team],
                "away_team_id": team_ids[away_team],
                "home_goals": clean_value(row["home_goals"]),
                "away_goals": clean_value(row["away_goals"]),
                "full_time_result": clean_value(row["full_time_result"]),
                "half_time_home_goals": clean_value(
                    row["half_time_home_goals"]
                ),
                "half_time_away_goals": clean_value(
                    row["half_time_away_goals"]
                ),
                "referee": clean_value(row["referee"]),
            },
        )

        match_id = result.scalar_one_or_none()

        if match_id is None:
            match_id = connection.execute(
                text("""
                    SELECT match_id
                    FROM gold.fact_matches
                    WHERE source_match_key = :source_match_key
                """),
                {"source_match_key": source_match_key},
            ).scalar_one()

        loaded_count += 1

        load_match_team_stats(
            connection,
            match_id,
            team_ids[home_team],
            team_ids[away_team],
            row,
        )

    return loaded_count


def load_match_team_stats(
    connection,
    match_id,
    home_team_id,
    away_team_id,
    row,
):
    """Load home and away team statistics for one match."""

    stats_mapping = [
        ("shots", "home_shots", "away_shots"),
        ("shots_on_target", "home_shots_on_target", "away_shots_on_target"),
        ("corners", "home_corners", "away_corners"),
        ("fouls", "home_fouls", "away_fouls"),
        ("yellow_cards", "home_yellow_cards", "away_yellow_cards"),
        ("red_cards", "home_red_cards", "away_red_cards"),
    ]

    teams = [
        (home_team_id, True),
        (away_team_id, False),
    ]

    for team_id, is_home in teams:
        stats = {}

        for target_column, home_column, away_column in stats_mapping:
            source_column = home_column if is_home else away_column
            stats[target_column] = clean_value(row[source_column])

        connection.execute(
            text("""
                INSERT INTO gold.fact_team_match_stats (
                    match_id,
                    team_id,
                    is_home,
                    shots,
                    shots_on_target,
                    corners,
                    fouls,
                    yellow_cards,
                    red_cards,
                    created_at
                )
                VALUES (
                    :match_id,
                    :team_id,
                    :is_home,
                    :shots,
                    :shots_on_target,
                    :corners,
                    :fouls,
                    :yellow_cards,
                    :red_cards,
                    CURRENT_TIMESTAMP
                )
                ON CONFLICT (match_id, team_id)
                DO UPDATE SET
                    is_home = EXCLUDED.is_home,
                    shots = EXCLUDED.shots,
                    shots_on_target = EXCLUDED.shots_on_target,
                    corners = EXCLUDED.corners,
                    fouls = EXCLUDED.fouls,
                    yellow_cards = EXCLUDED.yellow_cards,
                    red_cards = EXCLUDED.red_cards
            """),
            {
                "match_id": match_id,
                "team_id": team_id,
                "is_home": is_home,
                **stats,
            },
        )

def start_etl_run(connection, source_name, season_code):
    """Create an ETL run record and return its ID."""

    result = connection.execute(
        text("""
            INSERT INTO ops.etl_runs (
                source_name,
                season_code,
                status,
                started_at,
                records_extracted,
                records_loaded
            )
            VALUES (
                :source_name,
                :season_code,
                'RUNNING',
                CURRENT_TIMESTAMP,
                0,
                0
            )
            RETURNING run_id
        """),
        {
            "source_name": source_name,
            "season_code": season_code,
        },
    )

    return result.scalar_one()


def complete_etl_run(
    connection,
    run_id,
    records_extracted,
    records_loaded,
):
    """Mark an ETL run as successfully completed."""

    connection.execute(
        text("""
            UPDATE ops.etl_runs
            SET
                status = 'SUCCESS',
                finished_at = CURRENT_TIMESTAMP,
                records_extracted = :records_extracted,
                records_loaded = :records_loaded,
                error_message = NULL
            WHERE run_id = :run_id
        """),
        {
            "run_id": run_id,
            "records_extracted": records_extracted,
            "records_loaded": records_loaded,
        },
    )


def fail_etl_run(connection, run_id, error_message):
    """Mark an ETL run as failed."""

    connection.execute(
        text("""
            UPDATE ops.etl_runs
            SET
                status = 'FAILED',
                finished_at = CURRENT_TIMESTAMP,
                error_message = :error_message
            WHERE run_id = :run_id
        """),
        {
            "run_id": run_id,
            "error_message": str(error_message)[:5000],
        },
    )



def main():

    silver_path = (
        PROJECT_ROOT
        / "data"
        / "silver"
        / "football_data"
        / "premier_league_2024_2025_matches.csv"
    )

    source_name = "football_data"
    season_code = "2425"

    print("Reading Silver data...")
    matches = pd.read_csv(silver_path)

    records_extracted = len(matches)
    run_id = None

    engine = get_database_engine()

    try:
        # First, create the ETL run record in its own transaction.
        with engine.begin() as connection:
            run_id = start_etl_run(
                connection,
                source_name,
                season_code,
            )

        print(f"ETL run started. Run ID: {run_id}")

        # Load warehouse data in a separate transaction.
        with engine.begin() as connection:

            print("Loading dimensions...")

            season_id = get_or_create_season(
                connection,
                season_code=season_code,
                start_year=2024,
                end_year=2025,
            )

            team_ids = load_teams(connection, matches)
            load_dates(connection, matches)
            load_match_results(connection)

            print("Loading fact tables...")

            loaded_count = load_fact_matches(
                connection,
                matches,
                season_id,
                team_ids,
            )

        # Mark the run as successful in a separate transaction.
        with engine.begin() as connection:
            complete_etl_run(
                connection,
                run_id,
                records_extracted,
                loaded_count,
            )

        print("Loading completed.")
        print(f"ETL run status: SUCCESS")
        print(f"Run ID: {run_id}")
        print(f"Season ID: {season_id}")
        print(f"Teams: {len(team_ids)}")
        print(f"Matches processed: {loaded_count}")
        print(f"Expected team statistics: {loaded_count * 2}")

    except Exception as error:
        print(f"Loading failed: {error}")

        if run_id is not None:
            try:
                with engine.begin() as connection:
                    fail_etl_run(connection, run_id, error)
            except Exception as logging_error:
                print(f"Could not update ETL run status: {logging_error}")

        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()