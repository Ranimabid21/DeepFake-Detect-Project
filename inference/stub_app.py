import random
import time
from fastapi import FastAPI, File, UploadFile

app = FastAPI(title="Stub inference service")

@app.get("/health")
def health():
    return {"status": "ok", "model_version": "stub-v0"}

@app.post("/predict")
def predict(file: UploadFile = File(...)):
    time.sleep(3)  # so the "processing" status is visible
    scores = [round(random.random(), 4) for _ in range(20)]
    p = sum(scores) / len(scores)
    fake = p > 0.5
    return {
        "verdict": "fake" if fake else "real",
        "confidence": round(p if fake else 1 - p, 4),
        "fake_probability": round(p, 4),
        "frame_scores": scores,
        "model_version": "stub-v0",
        "processing_seconds": 3.0,
        "frame_times": [i * 0.5 for i in range(20)],
    }