import pandas as pd
import pytest

from src.transform import football_data_transformer as transformer


def create_valid_bronze_data():
    """Create sample Bronze data with two valid matches."""

    return pd.DataFrame({
        "Date": ["16/08/2024", "17/08/2024"],
        "HomeTeam": ["Man United", "Liverpool"],
        "AwayTeam": ["Fulham", "Ipswich"],
        "FTHG": [1, 0],
        "FTAG": [0, 2],
        "FTR": ["H", "A"],
        "HTHG": [0, 0],
        "HTAG": [0, 0],
        "Referee": ["R Jones", "T Robinson"],
        "HS": [14, 7],
        "AS": [10, 18],
        "HST": [5, 2],
        "AST": [2, 5],
        "HC": [7, 2],
        "AC": [8, 10],
        "HF": [12, 9],
        "AF": [10, 18],
        "HY": [2, 3],
        "AY": [3, 1],
        "HR": [0, 0],
        "AR": [0, 0],
    })


def run_transform(monkeypatch, tmp_path, data):
    """Save temporary Bronze data and run transformation."""

    input_file = tmp_path / "bronze.csv"
    output_dir = tmp_path / "silver"

    data.to_csv(input_file, index=False)

    monkeypatch.setattr(transformer, "INPUT_FILE", input_file)
    monkeypatch.setattr(transformer, "OUTPUT_DIR", output_dir)
    monkeypatch.setattr(
        transformer,
        "OUTPUT_FILE",
        output_dir / "matches.csv",
    )

    transformer.transform_football_data()

    return pd.read_csv(output_dir / "matches.csv")


def test_transform_success(monkeypatch, tmp_path):
    """Valid data should be transformed and saved."""

    result = run_transform(
        monkeypatch,
        tmp_path,
        create_valid_bronze_data(),
    )

    assert len(result) == 2
    assert len(result.columns) == 21

    assert "match_date" in result.columns
    assert "home_team" in result.columns
    assert "away_team" in result.columns

    assert result.loc[0, "match_date"] == "2024-08-16"
    assert result.loc[0, "full_time_result"] == "H"


def test_transform_missing_input_file(monkeypatch, tmp_path):
    """Missing Bronze file should raise FileNotFoundError."""

    monkeypatch.setattr(
        transformer,
        "INPUT_FILE",
        tmp_path / "missing.csv",
    )

    with pytest.raises(FileNotFoundError):
        transformer.transform_football_data()


def test_transform_missing_columns(monkeypatch, tmp_path):
    """Missing required columns should raise ValueError."""

    data = create_valid_bronze_data()
    data = data.drop(columns=["HomeTeam"])

    with pytest.raises(ValueError, match="Missing columns"):
        run_transform(monkeypatch, tmp_path, data)


def test_transform_empty_dataset(monkeypatch, tmp_path):
    """Empty dataset should raise ValueError."""

    data = create_valid_bronze_data().iloc[0:0]

    with pytest.raises(ValueError, match="Empty dataset"):
        run_transform(monkeypatch, tmp_path, data)


def test_transform_invalid_date(monkeypatch, tmp_path):
    """Invalid match date should raise ValueError."""

    data = create_valid_bronze_data()
    data.loc[0, "Date"] = "invalid-date"

    with pytest.raises(ValueError, match="Incorrect or missing"):
        run_transform(monkeypatch, tmp_path, data)


def test_transform_missing_required_values(monkeypatch, tmp_path):
    """Missing required values should raise ValueError."""

    data = create_valid_bronze_data()
    data.loc[0, "HomeTeam"] = None

    with pytest.raises(ValueError, match="Required data missing"):
        run_transform(monkeypatch, tmp_path, data)


def test_transform_invalid_result(monkeypatch, tmp_path):
    """Invalid result code should raise ValueError."""

    data = create_valid_bronze_data()
    data.loc[0, "FTR"] = "X"

    with pytest.raises(ValueError, match="Incorrect data results"):
        run_transform(monkeypatch, tmp_path, data)


def test_transform_negative_goals(monkeypatch, tmp_path):
    """Negative goals should raise ValueError."""

    data = create_valid_bronze_data()
    data.loc[0, "FTHG"] = -1

    with pytest.raises(ValueError, match="Negative value"):
        run_transform(monkeypatch, tmp_path, data)


def test_transform_duplicate_matches(monkeypatch, tmp_path):
    """Duplicate matches should raise ValueError."""

    data = create_valid_bronze_data()
    duplicate = data.iloc[[0]].copy()

    data = pd.concat(
        [data, duplicate],
        ignore_index=True,
    )

    with pytest.raises(ValueError, match="Matches duplicated"):
        run_transform(monkeypatch, tmp_path, data)