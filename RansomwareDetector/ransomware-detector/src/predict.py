"""Real-time prediction logic"""
import joblib
import pandas as pd
from pathlib import Path

MODEL_PATH = Path("models/ransomware_model.pkl")

def predict(sample: dict):
    if not MODEL_PATH.exists():
        raise RuntimeError("Model file not found")

    model = joblib.load(MODEL_PATH)
    df = pd.DataFrame([sample])

    score = model.predict_proba(df)[0][1]
    return score

if __name__ == "__main__":
    test_sample = {
        "file_modifications": 2,
        "unique_files": 2
    }

    score = predict(test_sample)
    print("[OK] Ransomware score:", round(score, 3))
