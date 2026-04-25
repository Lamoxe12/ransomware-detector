"""
Persist events to disk (no DB yet)
Goal
    Don’t lose detections on restart
    Audit trail
"""
import json
from pathlib import Path

LOG_FILE = Path("data/detections.jsonl")
LOG_FILE.parent.mkdir(exist_ok=True)

def persist(event: dict):
    with LOG_FILE.open("a") as f:
        f.write(json.dumps(event) + "\n")
