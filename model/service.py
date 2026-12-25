import os
import tempfile
import threading
import time

import cv2
import numpy as np
import torch
from fastapi import FastAPI, File, HTTPException, UploadFile

from dataset import MEAN, STD
from model import DeepfakeNet
from preprocess import process_image, process_video

CKPT = os.environ.get("MODEL_CKPT", r"C:\Users\Ranim\deepfake\checkpoints\v5\best.pt")
device = "cuda" if torch.cuda.is_available() else "cpu"
torch.set_num_threads(os.cpu_count())
IMAGE_EXT = {".jpg", ".jpeg", ".png"}

ck = torch.load(CKPT, map_location=device, weights_only=True)
model = DeepfakeNet().to(device)
model.load_state_dict(ck["model"])
model.eval()
MODEL_VERSION = ck["model_version"]
lock = threading.Lock()  # one file at a time on the GPU


def predict_faces(faces):
    x = torch.from_numpy(faces).permute(0, 3, 1, 2).float() / 255   # (20, 3, 112, 112)
    x = ((x - MEAN) / STD).unsqueeze(0).to(device)                  # (1, 20, 3, 112, 112)
    with torch.inference_mode(), torch.autocast(device_type=device, enabled=(device == "cuda")):
        v, f = model(x)
    return torch.sigmoid(v.float()).item(), torch.sigmoid(f.float())[0].tolist()


def readable_video(path):
    cap = cv2.VideoCapture(path)
    ok = cap.isOpened() and int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) > 0
    cap.release()
    return ok


def frame_times_for(path, n):
    """Time in seconds of each analyzed frame (same evenly spaced indices as preprocess.py)."""
    cap = cv2.VideoCapture(path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    cap.release()
    if total <= 0:
        return [0.0] * n
    idx = np.linspace(0, total - 1, n).astype(int)
    return [round(float(i) / fps, 2) for i in idx]


def smooth(scores, w=3):
    """Moving average so the curve is readable. The video-level score is not smoothed."""
    a = np.array(scores, dtype=float)
    padded = np.pad(a, w // 2, mode="edge")
    return np.convolve(padded, np.ones(w) / w, mode="valid").tolist()


# warm-up so the first real request is not slow
predict_faces(np.zeros((20, 112, 112, 3), dtype=np.uint8))

app = FastAPI(title="Deepfake inference service")


@app.get("/health")
def health():
    return {"status": "ok", "model_version": MODEL_VERSION, "device": device}


@app.post("/predict")
def predict(file: UploadFile = File(...)):
    t0 = time.time()
    ext = os.path.splitext(file.filename or "")[1].lower()
    is_image = ext in IMAGE_EXT
    fd, path = tempfile.mkstemp(suffix=ext or ".mp4")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(file.file.read())
        with lock:
            if is_image:
                if cv2.imread(path) is None:
                    raise HTTPException(status_code=422, detail="unreadable_file")
                faces = process_image(path)
            else:
                if not readable_video(path):
                    raise HTTPException(status_code=422, detail="unreadable_file")
                faces = process_video(path)
            if faces is None:
                raise HTTPException(status_code=422, detail="no_face_detected")
            p, frame_scores = predict_faces(faces)
            if is_image:
                scores, times = [p], [0.0]
            else:
                scores, times = smooth(frame_scores), frame_times_for(path, len(frame_scores))
    finally:
        os.remove(path)

    fake = p > 0.5
    return {
        "verdict": "fake" if fake else "real",
        "confidence": round(p if fake else 1 - p, 4),
        "fake_probability": round(p, 4),
        "frame_scores": [round(s, 4) for s in scores],
        "frame_times": times,
        "model_version": MODEL_VERSION,
        "processing_seconds": round(time.time() - t0, 2),
    }