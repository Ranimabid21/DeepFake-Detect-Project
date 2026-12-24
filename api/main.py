from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.analyses import router as analyses_router
from routes.auth import router as auth_router

app = FastAPI(title="Deepfake detector API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"],
                   allow_methods=["*"], allow_headers=["*"])
app.include_router(analyses_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
@app.get("/health")
def health():
    return {"ok": True}