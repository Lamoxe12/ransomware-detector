"""
    TRAINING SCRIPT

Label data (simulate ransomware)
For prototype:
- Benign: < 5 file mods/sec
- Ransomware-like: ≥ 20 file mods/sec
"""
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from pathlib import Path
import joblib

FEATURES_FILE = Path("data/features/features.csv")
MODEL_DIR = Path("models")
MODEL_PATH = MODEL_DIR / "ransomware_model.pkl"

def train():
    if not FEATURES_FILE.exists():
        raise RuntimeError("features.csv not found")

    df = pd.read_csv(FEATURES_FILE)

    if df.empty:
        raise RuntimeError("features.csv is empty")

    # Simple prototype labeling rule
    # High burst of file modifications == ransomware-like
    df["label"] = (df["file_modifications"] >= 15).astype(int)

    X = df[["file_modifications", "unique_files"]]
    y = df["label"]

    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42
    )
    model.fit(X, y)

    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    print("[OK] Model trained and saved to:", MODEL_PATH)

if __name__ == "__main__":
    train()
