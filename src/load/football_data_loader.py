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

if __name__ == "__main__":
    silver_path = (
        PROJECT_ROOT
        / "data"
        / "silver"
        / "football_data"
        / "premier_league_2024_2025_matches.csv"
    )

    matches = pd.read_csv(silver_path)
    engine = get_database_engine()

    with engine.begin() as connection:
        team_ids = load_teams(connection, matches)

    print(f"Teams in database: {len(team_ids)}")

    engine.dispose()