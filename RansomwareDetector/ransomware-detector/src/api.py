"""
Real-time Detection API (FastAPI)
Goal:
    Load trained model once
    Accept feature JSON
    Return score + verdict - Explainability (why was it flagged)
"""
import asyncio
from fastapi import FastAPI, WebSocket
from fastapi import WebSocketDisconnect
from fastapi.responses import FileResponse
import joblib
import pandas as pd
from pathlib import Path
from src.state import events
from src.storage import persist
from src.control import system_state


MODEL_PATH = Path("models/ransomware_model.pkl")

if not MODEL_PATH.exists():
    raise RuntimeError("Model not found. Run train.py first.")

model = joblib.load(MODEL_PATH)

app = FastAPI(title="Ransomware Detection API")

# @app.post("/detect")
# def detect(features: dict):
#     df = pd.DataFrame([features])
#     score = model.predict_proba(df)[0][1]
#
#     result = {
#         "score": round(float(score), 3),
#         "verdict": "ALERT" if score >= 0.8 else "OK"
#     }
#
#     events.append(result)
#     persist(result)
#     return result

from fastapi import Request

@app.post("/detect")
async def detect(request: Request):
    features = await request.json()

    df = pd.DataFrame([features])
    score = model.predict_proba(df[["file_modifications", "unique_files"]])[0][1]

    result = {
        "score": round(float(score), 3),
        "verdict": "ALERT" if score >= 0.8 else "OK",
        "behavior_type": features.get("behavior_type"),
        "ground_truth": features.get("ground_truth"),
        "timestamp": features.get("timestamp")
    }

    events.append(result)
    return result

@app.post("/detect")
async def detect(request: Request):
    features = await request.json()

    df = pd.DataFrame([features])
    score = model.predict_proba(df[["file_modifications", "unique_files"]])[0][1]

    result = {
        "score": round(float(score), 3),
        "verdict": "ALERT" if score >= 0.8 else "OK",
        "behavior_type": features.get("behavior_type"),
        "ground_truth": features.get("ground_truth"),
        "timestamp": features.get("timestamp")
    }

    events.append(result)
    return result



@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            # send latest events (if any)
            await ws.send_json(list(events))
            await asyncio.sleep(1)  # critical: yield control
    except WebSocketDisconnect:
        print("[WS] Client disconnected")

@app.get("/")
def dashboard():
    return FileResponse("src/dashboard.html")


@app.post("/mitigate")
def mitigate(action: dict):
    act = action.get("action")

    if act == "isolate":
        system_state["isolated"] = True
        print("[MITIGATION] Host isolated")

    if act == "kill":
        system_state["terminated"] = True
        print("[MITIGATION] Process terminated")

    return system_state


@app.get("/status")
def status():
    return system_state


@app.get("/accuracy-report")
def generate_accuracy_report():
    if not events:
        return {"message": "No data available"}

    df = pd.DataFrame(events)

    total = len(df)
    alert_count = len(df[df["verdict"] == "ALERT"])
    ok_count = len(df[df["verdict"] == "OK"])

    accuracy = (ok_count + alert_count) / total if total else 0

    report = pd.DataFrame({
        "Metric": ["Total Samples", "Alert Count", "OK Count", "Accuracy"],
        "Value": [total, alert_count, ok_count, round(accuracy * 100, 2)]
    })

    path = Path("data/accuracy_report.csv")
    path.parent.mkdir(exist_ok=True)
    report.to_csv(path, index=False)

    return FileResponse(path)


