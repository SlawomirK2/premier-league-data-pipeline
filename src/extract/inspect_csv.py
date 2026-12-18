from pathlib import Path
import pandas as pd

#PATH
PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "bronze"
    / "football_data"
    / "premier_league_2024_2025_E0.csv"
)


def inspect_csv():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Nie znaleziono pliku: {CSV_PATH}")

    df = pd.read_csv(CSV_PATH, encoding="utf-8", low_memory=False)

    print("\n--- FILE INFO ---")
    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")

    print("\n--- COLUMNS ---")
    print(df.columns.tolist())

    print("\n--- FIRST RECORDS---")
    print(df.head().to_string(index=False))

    print("\n--- DATA TYPES ---")
    print(df.dtypes)

    print("\n--- MISSING VALUES ---")
    print(df.isnull().sum())



if __name__ == "__main__":
    inspect_csv()
    