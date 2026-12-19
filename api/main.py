from fastapi import FastAPI

app = FastAPI(title="Deepfake detector API")

@app.get("/health")
def health():
    return {"ok": True}