from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "bronze"
    / "football_data"
    / "premier_league_2024_2025_E0.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "silver"
    / "football_data"
)

OUTPUT_FILE = (
    OUTPUT_DIR
    / "premier_league_2024_2025_matches.csv"
)



COLUMN_MAPPING = {
    "Date": "match_date",
    "HomeTeam": "home_team",
    "AwayTeam": "away_team",
    "FTHG": "home_goals",
    "FTAG": "away_goals",
    "FTR": "full_time_result",
    "HTHG": "half_time_home_goals",
    "HTAG": "half_time_away_goals",
    "Referee": "referee",
    "HS": "home_shots",
    "AS": "away_shots",
    "HST": "home_shots_on_target",
    "AST": "away_shots_on_target",
    "HC": "home_corners",
    "AC": "away_corners",
    "HF": "home_fouls",
    "AF": "away_fouls",
    "HY": "home_yellow_cards",
    "AY": "away_yellow_cards",
    "HR": "home_red_cards",
    "AR": "away_red_cards",
}


REQUIRED_COLUMNS = [
    "Date", "HomeTeam", "AwayTeam",
    "FTHG", "FTAG", "FTR",
    "HTHG", "HTAG", "Referee",
    "HS", "AS", "HST", "AST",
    "HC", "AC", "HF", "AF",
    "HY", "AY", "HR", "AR",
]


INTEGER_COLUMNS = [
    "home_goals",
    "away_goals",
    "half_time_home_goals",
    "half_time_away_goals",
    "home_shots",
    "away_shots",
    "home_shots_on_target",
    "away_shots_on_target",
    "home_corners",
    "away_corners",
    "home_fouls",
    "away_fouls",
    "home_yellow_cards",
    "away_yellow_cards",
    "home_red_cards",
    "away_red_cards",
]


def transform_football_data():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not Found: {INPUT_FILE}"
        )

    print("Reading data...")

    df = pd.read_csv(
        INPUT_FILE,
        encoding="utf-8",
        low_memory=False,
    )

    
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )


    df = df[list(COLUMN_MAPPING.keys())].copy()


    df = df.rename(columns=COLUMN_MAPPING)

    print("Converting data types...")

  
    df["match_date"] = pd.to_datetime(
        df["match_date"],
        dayfirst=True,
        errors="coerce",
    )


    # Nullable Int64 keeps missing values as <NA>.
    for column in INTEGER_COLUMNS:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        ).astype("Int64")


    for column in ["home_team", "away_team", "referee"]:
        df[column] = df[column].astype("string").str.strip()

    df["full_time_result"] = (
        df["full_time_result"].astype("string").str.strip()
    )

    print("Data validation...")

    if df.empty:
        raise ValueError("Empty dataset.")

    if df["match_date"].isna().any():
        raise ValueError("Incorrect or missing records.")

    required_values = [
        "home_team",
        "away_team",
        "home_goals",
        "away_goals",
        "full_time_result",
    ]

    if df[required_values].isna().any().any():
        raise ValueError(
            "Required data missing."
        )

    if not df["full_time_result"].isin(["H", "D", "A"]).all():
        raise ValueError("Incorrect data results H/D/A.")

    if (df[["home_goals", "away_goals"]] < 0).any().any():
        raise ValueError("Negative value of goals.")

    duplicate_matches = df.duplicated(
        subset=["match_date", "home_team", "away_team"]
    )

    if duplicate_matches.any():
        raise ValueError("Matches duplicated.")

    # Data format YYYY-MM-DD.
    df["match_date"] = df["match_date"].dt.strftime("%Y-%m-%d")

    # Writting to silver
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8",
    )

    print("\nTransformation ended.")
    print(f"Matches: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    transform_football_data()