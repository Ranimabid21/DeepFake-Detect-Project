from contextlib import asynccontextmanager
from datetime import datetime, timedelta

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db import SessionLocal
from models import AnalysisTask
from routes.analyses import router as analyses_router
from routes.auth import router as auth_router


@asynccontextmanager
async def lifespan(app):
    # At startup, close analyses that were interrupted by a crash or restart
    limit = datetime.utcnow() - timedelta(minutes=15)
    with SessionLocal() as db:
        db.query(AnalysisTask).filter(
            AnalysisTask.status == "processing", AnalysisTask.started_at < limit
        ).update({"status": "error", "error_message": "Analysis interrupted"})
        db.commit()
    yield


app = FastAPI(title="Deepfake detector API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"],
                   allow_methods=["*"], allow_headers=["*"])
app.include_router(analyses_router, prefix="/api")
app.include_router(auth_router, prefix="/api")


@app.get("/health")
def health():
    return {"ok": True}