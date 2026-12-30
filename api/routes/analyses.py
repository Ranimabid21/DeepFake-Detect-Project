import uuid
from pathlib import Path
from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from auth import get_current_user
from db import get_db
from models import AnalysisTask, FileRecord, FrameScore, User
from services import run_analysis

router = APIRouter()

IMAGE_EXT = {".jpg", ".jpeg", ".png"}
ALLOWED_EXT = {".mp4", ".mov", ".avi"} | IMAGE_EXT
MAX_BYTES = 100 * 1024 * 1024
STORAGE = Path(__file__).resolve().parent.parent / "storage"

@router.post("/analyses", status_code=202)
def create_analysis(background_tasks: BackgroundTasks, file: UploadFile = File(...),
                    db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    name = Path(file.filename or "").name
    ext = Path(name).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(400, "Unsupported format. Allowed: .mp4 .mov .avi .jpg .jpeg .png")
    if not (file.content_type or "").startswith(("video/", "image/")):
        raise HTTPException(400, "The file must be a video or an image")

    STORAGE.mkdir(exist_ok=True)
    stored = STORAGE / f"{uuid.uuid4().hex}_{name}"
    size, too_big = 0, False
    with open(stored, "wb") as out:
        while chunk := file.file.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_BYTES:
                too_big = True
                break
            out.write(chunk)
    if too_big:
        stored.unlink(missing_ok=True)
        raise HTTPException(400, "File too large. Maximum size is 100 MB")

    rec = FileRecord(user_id=user.id, original_name=name, stored_path=str(stored),
                     mime_type=file.content_type, size_bytes=size,
                     kind="image" if ext in IMAGE_EXT else "video")
    task = AnalysisTask(file=rec, status="pending")
    db.add_all([rec, task])
    db.commit()
    db.refresh(task)
    background_tasks.add_task(run_analysis, task.id)
    return {"id": task.id, "status": task.status}

@router.get("/analyses/{task_id}")
def get_analysis(task_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.get(AnalysisTask, task_id)
    if task is None:
        raise HTTPException(404, "Analysis not found")
    if task.file.user_id != user.id:
        raise HTTPException(404, "Analysis not found")

    scores = (db.query(FrameScore).filter(FrameScore.task_id == task.id)
              .order_by(FrameScore.frame_index).all())
    times = [s.timestamp_s for s in scores]
    if any(t is None for t in times):
        times = []  # old analyses have no timestamps

    return {
        "id": task.id,
        "status": task.status,
        "filename": task.file.original_name,
        "verdict": task.verdict,
        "confidence": task.confidence,
        "frame_scores": [s.score for s in scores],  # empty list until the analysis is done
        "frame_times": times,
        "model_version": task.model_version.name if task.model_version else None,
        "error_message": task.error_message,
        "processing_seconds": (
            round((task.finished_at - task.started_at).total_seconds(), 1)
            if task.started_at and task.finished_at else None
        ),
    }
@router.get("/analyses")
def list_analyses(limit: int = 20, offset: int = 0,
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    limit, offset = max(1, min(limit, 100)), max(0, offset)
    tasks = (db.query(AnalysisTask)
             .join(FileRecord, AnalysisTask.file_id == FileRecord.id)
             .filter(FileRecord.user_id == user.id)
             .order_by(AnalysisTask.created_at.desc(), AnalysisTask.id.desc())
             .offset(offset).limit(limit).all())
    return [{
        "id": t.id,
        "filename": t.file.original_name,
        "status": t.status,
        "verdict": t.verdict,
        "confidence": t.confidence,
        "model_version": t.model_version.name if t.model_version else None,
        "created_at": t.created_at.isoformat(),
    } for t in tasks]