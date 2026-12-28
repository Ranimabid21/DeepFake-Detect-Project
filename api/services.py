import os
from datetime import datetime
import httpx
from db import SessionLocal
from models import AnalysisTask, FrameScore, ModelVersion

INFERENCE_URL = os.getenv("INFERENCE_URL", "http://localhost:8001")

def run_analysis(task_id: int):
    db = SessionLocal()
    try:
        task = db.get(AnalysisTask, task_id)
        task.status = "processing"
        task.started_at = datetime.utcnow()
        db.commit()

        with open(task.file.stored_path, "rb") as f:
            r = httpx.post(INFERENCE_URL + "/predict",
                           files={"file": (task.file.original_name, f)}, timeout=300)
            if r.status_code != 200:
             detail = "Inference failed"
            if r.headers.get("content-type", "").startswith("application/json"):
                detail = r.json().get("detail", detail)
            if isinstance(detail, dict):
                detail = detail.get("error") or detail.get("detail") or str(detail)
            messages = {
                "unreadable_file": "This video can't be read",
                "no_face_detected": "No face found in this video",
            }
            raise RuntimeError(messages.get(str(detail), str(detail)))

        data = r.json()
        mv = db.query(ModelVersion).filter_by(name=data["model_version"]).first()
        if mv is None:
            mv = ModelVersion(name=data["model_version"])
            db.add(mv)
            db.flush()

        times = data.get("frame_times") or []
        for i, s in enumerate(data["frame_scores"]):
            t = times[i] if i < len(times) else None
            db.add(FrameScore(task_id=task.id, frame_index=i, score=s, timestamp_s=t))

        task.verdict = data["verdict"]
        task.confidence = data["confidence"]
        task.model_version_id = mv.id
        task.status = "done"
        task.finished_at = datetime.utcnow()
        db.commit()
    except Exception as e:
        db.rollback()
        task = db.get(AnalysisTask, task_id)
        task.status = "error"
        task.error_message = str(e)[:500]
        task.finished_at = datetime.utcnow()
        db.commit()
    finally:
        db.close()