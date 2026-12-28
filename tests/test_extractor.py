import pandas as pd
import pytest
import requests

from src.extract import football_data_extractor as extractor


REQUIRED_COLUMNS = [
    "Date", "HomeTeam", "AwayTeam",
    "FTHG", "FTAG", "FTR",
    "HTHG", "HTAG", "Referee",
    "HS", "AS", "HST", "AST",
    "HC", "AC", "HF", "AF",
    "HY", "AY", "HR", "AR",
]


class MockResponse:
    """Simulate an HTTP response."""

    def __init__(self, content):
        self.content = content

    def raise_for_status(self):
        pass


def create_valid_csv():
    """Create sample CSV data with all required columns."""

    data = {
        column: [None] for column in REQUIRED_COLUMNS
    }

    data.update({
        "Date": ["16/08/2024"],
        "HomeTeam": ["Man United"],
        "AwayTeam": ["Fulham"],
        "FTHG": [1],
        "FTAG": [0],
        "FTR": ["H"],
    })

    df = pd.DataFrame(data)

    return df.to_csv(index=False).encode("utf-8")


def test_extract_football_data_success(monkeypatch, tmp_path):
    """Valid data should be downloaded and saved."""

    output_file = tmp_path / "matches.csv"

    monkeypatch.setattr(extractor, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(extractor, "OUTPUT_FILE", output_file)

    response = MockResponse(create_valid_csv())

    monkeypatch.setattr(
        extractor.requests,
        "get",
        lambda *args, **kwargs: response,
    )

    extractor.extract_football_data()

    assert output_file.exists()

    result = pd.read_csv(output_file)

    assert len(result) == 1
    assert "HomeTeam" in result.columns


def test_extract_football_data_http_error(monkeypatch, tmp_path):
    """HTTP errors should be propagated."""

    monkeypatch.setattr(extractor, "OUTPUT_DIR", tmp_path)

    def mock_get(*args, **kwargs):
        raise requests.HTTPError("404 Not Found")

    monkeypatch.setattr(extractor.requests, "get", mock_get)

    with pytest.raises(requests.HTTPError):
        extractor.extract_football_data()


def test_extract_football_data_empty_response(monkeypatch, tmp_path):
    """An empty HTTP response should raise ValueError."""

    monkeypatch.setattr(extractor, "OUTPUT_DIR", tmp_path)

    response = MockResponse(b"")

    monkeypatch.setattr(
        extractor.requests,
        "get",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(ValueError, match="Empty file"):
        extractor.extract_football_data()


def test_extract_football_data_missing_columns(monkeypatch, tmp_path):
    """Missing required columns should raise ValueError."""

    output_file = tmp_path / "matches.csv"

    monkeypatch.setattr(extractor, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(extractor, "OUTPUT_FILE", output_file)

    invalid_data = pd.DataFrame({
        "Date": ["16/08/2024"],
        "HomeTeam": ["Man United"],
        "AwayTeam": ["Fulham"],
    })

    response = MockResponse(
        invalid_data.to_csv(index=False).encode("utf-8")
    )

    monkeypatch.setattr(
        extractor.requests,
        "get",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(ValueError, match="Missing columns"):
        extractor.extract_football_data()


def test_extract_football_data_empty_dataframe(monkeypatch, tmp_path):
    """A CSV without records should raise ValueError."""

    output_file = tmp_path / "matches.csv"

    monkeypatch.setattr(extractor, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(extractor, "OUTPUT_FILE", output_file)

    empty_data = pd.DataFrame(columns=REQUIRED_COLUMNS)

    response = MockResponse(
        empty_data.to_csv(index=False).encode("utf-8")
    )

    monkeypatch.setattr(
        extractor.requests,
        "get",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(ValueError, match="No records"):
        extractor.extract_football_data()