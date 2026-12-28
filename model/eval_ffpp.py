import csv
import json
from pathlib import Path

import numpy as np
import requests
from sklearn.metrics import roc_auc_score

ROOT = Path(r"C:\Users\Ranim\deepfake\ffpp")
URL = "http://127.0.0.1:8001/predict"
THR = 0.620  # threshold chosen on the Celeb-DF validation set; NOT tuned on FF++
DOCS = Path(__file__).resolve().parent.parent / "docs"

GROUPS = {
    "original": ("original_sequences/youtube", 0),
    "Deepfakes": ("manipulated_sequences/Deepfakes", 1),
    "FaceSwap": ("manipulated_sequences/FaceSwap", 1),
    "Face2Face": ("manipulated_sequences/Face2Face", 1),
    "NeuralTextures": ("manipulated_sequences/NeuralTextures", 1),
}

rows, skipped = [], []
for group, (folder, label) in GROUPS.items():
    for path in sorted((ROOT / folder / "c23" / "videos").glob("*.mp4")):
        with open(path, "rb") as f:
            r = requests.post(URL, files={"file": (path.name, f, "video/mp4")}, timeout=300)
        if r.status_code != 200:
            skipped.append((group, path.name, r.status_code))
            print("SKIP", group, path.name, r.status_code, r.text[:80])
            continue
        p = float(r.json()["fake_probability"])
        rows.append((group, path.name, label, p))
        print(f"{group:15s} {path.name:20s} p_fake={p:.3f}")

with open(DOCS / "results" / "ffpp_predictions.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["method", "file", "label", "prob_fake"])
    w.writerows(rows)

y = np.array([r[2] for r in rows])
p = np.array([r[3] for r in rows])
m = np.array([r[0] for r in rows])
real = m == "original"

out = {"n_real": int(real.sum()), "n_fake": int((~real).sum()), "skipped": len(skipped)}
out["auc_all"] = float(roc_auc_score(y, p))
out["acc_at_0.5"] = float(((p > 0.5) == y).mean())
out[f"acc_at_{THR}"] = float(((p > THR) == y).mean())
out["real_correct_at_thr"] = float((p[real] <= THR).mean())
out["per_method"] = {}
for g in ["Deepfakes", "FaceSwap", "Face2Face", "NeuralTextures"]:
    sel = (m == g) | real
    out["per_method"][g] = {
        "n": int((m == g).sum()),
        "auc": float(roc_auc_score(y[sel], p[sel])),
        "fake_detected_at_thr": float((p[m == g] > THR).mean()),
    }
(DOCS / "metrics_ffpp.json").write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))