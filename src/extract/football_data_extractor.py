from pathlib import Path

import pandas as pd
import requests


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SEASON = "2425"
SOURCE_URL = (
    f"https://www.football-data.co.uk/mmz4281/{SEASON}/E0.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "bronze"
    / "football_data"
)

OUTPUT_FILE = OUTPUT_DIR / "premier_league_2024_2025_E0.csv"


def extract_football_data():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Downloading data from Football-Data.co.uk...")

    response = requests.get(SOURCE_URL, timeout=30)
    response.raise_for_status()

    if not response.content:
        raise ValueError("Empty file.")

    OUTPUT_FILE.write_bytes(response.content)


    df = pd.read_csv(OUTPUT_FILE, encoding="utf-8", low_memory=False)

    required_columns = [
        "Date", "HomeTeam", "AwayTeam",
        "FTHG", "FTAG", "FTR",
        "HTHG", "HTAG", "Referee",
        "HS", "AS", "HST", "AST",
        "HC", "AC", "HF", "AF",
        "HY", "AY", "HR", "AR"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    if df.empty:
        raise ValueError("No records in the file.")

    print(f"Matches: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    print(f"File: {OUTPUT_FILE}")


if __name__ == "__main__":
    extract_football_data()