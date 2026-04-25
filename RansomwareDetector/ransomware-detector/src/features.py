"""
Feature extraction (behavioral patterns)
- We detect bursts of file writes, a classic ransomware signal
"""
import json
import pandas as pd
from pathlib import Path

RAW_FILE = Path("data/raw/events.jsonl")
OUT_FILE = Path("data/features/features.csv")

def extract_features():
    rows = []

    with RAW_FILE.open() as f:
        for line in f:
            rows.append(json.loads(line))

    df = pd.DataFrame(rows)

    if df.empty:
        raise RuntimeError("No events found in raw data")

    # 1-second time window
    df["window"] = df["ts"].astype(int)

    features = (
        df.groupby("window")
        .agg(
            file_modifications=("event", "count"),
            unique_files=("path", "nunique"),
        )
        .reset_index()
    )

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    features.to_csv(OUT_FILE, index=False)

    print("[OK] Features generated")
    print(features.head())

if __name__ == "__main__":
    extract_features()
