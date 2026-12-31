import pandas as pd
import pytest
from unittest.mock import Mock, patch

from src.load import football_data_loader as loader


def create_valid_matches():
    """Create a small dataset with two matches."""

    return pd.DataFrame([
        {
            "match_date": "2024-08-16",
            "home_team": "Manchester United",
            "away_team": "Fulham",
            "home_goals": 1,
            "away_goals": 0,
            "full_time_result": "H",
            "half_time_home_goals": 0,
            "half_time_away_goals": 0,
            "referee": "Robert Jones",
            "home_shots": 14,
            "away_shots": 10,
            "home_shots_on_target": 5,
            "away_shots_on_target": 2,
            "home_corners": 7,
            "away_corners": 8,
            "home_fouls": 12,
            "away_fouls": 10,
            "home_yellow_cards": 2,
            "away_yellow_cards": 3,
            "home_red_cards": 0,
            "away_red_cards": 0,
        },
        {
            "match_date": "2024-08-17",
            "home_team": "Arsenal",
            "away_team": "Wolves",
            "home_goals": 2,
            "away_goals": 0,
            "full_time_result": "H",
            "half_time_home_goals": 1,
            "half_time_away_goals": 0,
            "referee": "Michael Oliver",
            "home_shots": 18,
            "away_shots": 9,
            "home_shots_on_target": 8,
            "away_shots_on_target": 2,
            "home_corners": 8,
            "away_corners": 2,
            "home_fouls": 9,
            "away_fouls": 14,
            "home_yellow_cards": 1,
            "away_yellow_cards": 3,
            "home_red_cards": 0,
            "away_red_cards": 0,
        },
    ])


def test_get_database_engine_missing_variables(monkeypatch):
    """Missing environment variables should raise ValueError."""

    for variable in [
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
    ]:
        monkeypatch.delenv(variable, raising=False)

    with pytest.raises(ValueError, match="Missing database configuration"):
        loader.get_database_engine()


def test_get_database_engine_success(monkeypatch):
    """Database engine should be created with valid configuration."""

    monkeypatch.setenv("DB_HOST", "localhost")
    monkeypatch.setenv("DB_PORT", "5433")
    monkeypatch.setenv("DB_NAME", "football_dw")
    monkeypatch.setenv("DB_USER", "epl_user")
    monkeypatch.setenv("DB_PASSWORD", "test_password")

    with patch.object(loader, "create_engine") as mock_create_engine:
        loader.get_database_engine()

    database_url = mock_create_engine.call_args[0][0]

    assert database_url == (
        "postgresql+psycopg://epl_user:test_password"
        "@localhost:5433/football_dw"
    )


def test_clean_value():
    """Pandas missing values should become None."""

    assert loader.clean_value(pd.NA) is None
    assert loader.clean_value(float("nan")) is None
    assert loader.clean_value(10) == 10
    assert loader.clean_value("Manchester United") == "Manchester United"


def test_get_or_create_season():
    """Season ID should be returned from the database."""

    connection = Mock()
    connection.execute.return_value.scalar_one.return_value = 1

    season_id = loader.get_or_create_season(
        connection,
        "2425",
        2024,
        2025,
    )

    assert season_id == 1
    assert connection.execute.call_count == 2


def test_load_teams():
    """Unique teams should be inserted and their IDs returned."""

    connection = Mock()
    connection.execute.return_value.all.return_value = [
        ("Manchester United", 1),
        ("Fulham", 2),
        ("Arsenal", 3),
        ("Wolves", 4),
    ]

    matches = create_valid_matches()

    team_ids = loader.load_teams(connection, matches)

    assert team_ids == {
        "Manchester United": 1,
        "Fulham": 2,
        "Arsenal": 3,
        "Wolves": 4,
    }

    # Four unique teams should be inserted, followed by one SELECT.
    assert connection.execute.call_count == 5


def test_load_dates():
    """Unique match dates should be inserted."""

    connection = Mock()
    connection.execute.return_value.scalar_one.return_value = 380

    matches = create_valid_matches()

    dates_count = loader.load_dates(connection, matches)

    assert dates_count == 380
    assert connection.execute.call_count == 3

    first_insert = connection.execute.call_args_list[0]
    parameters = first_insert.args[1]

    assert parameters["date_key"] == 20240816
    assert str(parameters["full_date"]) == "2024-08-16"
    assert parameters["day_of_week"] == 5


def test_load_match_results():
    """Three match result values should be inserted."""

    connection = Mock()

    loader.load_match_results(connection)

    assert connection.execute.call_count == 3


def test_load_match_team_stats():
    """Home and away statistics should both be inserted."""

    connection = Mock()
    matches = create_valid_matches()
    row = matches.iloc[0]

    loader.load_match_team_stats(
        connection,
        match_id=100,
        home_team_id=1,
        away_team_id=2,
        row=row,
    )

    assert connection.execute.call_count == 2

    home_parameters = connection.execute.call_args_list[0].args[1]
    away_parameters = connection.execute.call_args_list[1].args[1]

    assert home_parameters["team_id"] == 1
    assert home_parameters["is_home"] is True
    assert home_parameters["shots"] == 14

    assert away_parameters["team_id"] == 2
    assert away_parameters["is_home"] is False
    assert away_parameters["shots"] == 10


def test_load_fact_matches():
    """Match records should be loaded with team statistics."""

    connection = Mock()

    # Simulate two successful INSERT ... RETURNING match_id operations.
    connection.execute.return_value.scalar_one_or_none.side_effect = [
        100,
        101,
    ]

    matches = create_valid_matches()

    team_ids = {
        "Manchester United": 1,
        "Fulham": 2,
        "Arsenal": 3,
        "Wolves": 4,
    }

    with patch.object(loader, "load_match_team_stats") as mock_stats:
        loaded_count = loader.load_fact_matches(
            connection,
            matches,
            season_id=1,
            team_ids=team_ids,
        )

    assert loaded_count == 2
    assert connection.execute.call_count == 2
    assert mock_stats.call_count == 2


def test_load_fact_matches_existing_match():
    """Existing matches should be retrieved instead of duplicated."""

    connection = Mock()

    # INSERT returns None because the source_match_key already exists.
    # SELECT then returns the existing match ID.
    connection.execute.return_value.scalar_one_or_none.return_value = None
    connection.execute.return_value.scalar_one.return_value = 100

    matches = create_valid_matches().iloc[[0]]

    team_ids = {
        "Manchester United": 1,
        "Fulham": 2,
    }

    with patch.object(loader, "load_match_team_stats") as mock_stats:
        loaded_count = loader.load_fact_matches(
            connection,
            matches,
            season_id=1,
            team_ids=team_ids,
        )

    assert loaded_count == 1
    assert connection.execute.call_count == 2
    mock_stats.assert_called_once()


def test_start_etl_run():
    """A new ETL run should be created and its ID returned."""

    connection = Mock()
    connection.execute.return_value.scalar_one.return_value = 1

    run_id = loader.start_etl_run(
        connection,
        source_name="football_data",
        season_code="2425",
    )

    assert run_id == 1
    connection.execute.assert_called_once()

    parameters = connection.execute.call_args.args[1]

    assert parameters["source_name"] == "football_data"
    assert parameters["season_code"] == "2425"

    sql_query = str(connection.execute.call_args.args[0])

    assert "'RUNNING'" in sql_query
    assert "RETURNING run_id" in sql_query


def test_complete_etl_run():
    """A successful ETL run should be marked as SUCCESS."""

    connection = Mock()

    loader.complete_etl_run(
        connection,
        run_id=1,
        records_extracted=380,
        records_loaded=380,
    )

    connection.execute.assert_called_once()

    parameters = connection.execute.call_args.args[1]

    assert parameters["run_id"] == 1
    assert parameters["records_extracted"] == 380
    assert parameters["records_loaded"] == 380

    sql_query = str(connection.execute.call_args.args[0])

    assert "SUCCESS" in sql_query
    assert "finished_at" in sql_query
    assert "error_message = NULL" in sql_query


def test_fail_etl_run():
    """A failed ETL run should be marked as FAILED."""

    connection = Mock()

    error_message = "Database connection failed"

    loader.fail_etl_run(
        connection,
        run_id=1,
        error_message=error_message,
    )

    connection.execute.assert_called_once()

    parameters = connection.execute.call_args.args[1]

    assert parameters["run_id"] == 1
    assert parameters["error_message"] == error_message

    sql_query = str(connection.execute.call_args.args[0])

    assert "FAILED" in sql_query
    assert "finished_at" in sql_query
    assert "error_message" in sql_query