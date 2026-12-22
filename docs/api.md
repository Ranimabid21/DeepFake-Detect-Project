POST /api/analyses   (multipart file)  -> 202 {"id": 12, "status": "pending"}
GET  /api/analyses/12 -> {"id": 12, "status": "done", "filename": "a.mp4",
                          "verdict": "fake", "confidence": 0.91,
                          "frame_scores": [0.2, 0.9, 0.8],
                          "model_version": "v1"}
GET  /api/analyses   -> list of the logged-in user's analyses (Day 9)
POST /predict        (inference service, internal, port 8001) multipart file ->
                     {"verdict": "fake", "confidence": 0.91, "fake_probability": 0.91,
                      "frame_scores": [...], "model_version": "v1",
                      "processing_seconds": 3.2}
Statuses: pending, processing, done, error
