POST /api/analyses   (multipart file)  -> 202 {"id": 12, "status": "pending"}
                     400 {"detail": "Unsupported format. Allowed: .mp4 .mov .avi .jpg .jpeg .png"}
                     400 {"detail": "File too large. Maximum size is 100 MB"}

GET  /api/analyses/12 -> {"id": 12, "status": "done", "filename": "a.mp4",
                          "verdict": "fake", "confidence": 0.94,
                          "frame_scores": [0.2, 0.9, 0.8],
                          "frame_times": [0.0, 0.6, 1.2],
                          "model_version": "v5", "error_message": null}
                     404 {"detail": "Analysis not found"}

GET  /api/analyses   -> list of the logged-in user's analyses (Day 9)

POST /predict        (inference service, internal, port 8001) multipart file ->
                     {"verdict": "fake", "confidence": 0.94, "fake_probability": 0.94,
                      "frame_scores": [...20 values, smoothed (moving average of 3)...],
                      "frame_times": [0.0, 0.6, ...],
                      "model_version": "v5", "processing_seconds": 4.2}

Statuses: pending, processing, done, error

Notes:
- frame_scores and frame_times are [] (never null) until the analysis is done,
  and for old analyses that have no timestamps (frame_times only).
- frame_times has one timestamp in seconds per score, increasing from 0.
- An image returns a single score (frame_scores.length == 1). The frontend shows
  a note that image analysis is less reliable than video (about 62% accuracy).
- error_message is null unless status is "error".
- verdict is "real" or "fake"; confidence is the confidence in that verdict (0 to 1).
- Allowed formats: .mp4 .mov .avi .jpg .jpeg .png. Maximum size: 100 MB.