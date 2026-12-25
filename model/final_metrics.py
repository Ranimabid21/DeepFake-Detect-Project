import csv
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score, roc_curve)

EVAL = Path(r"C:\Users\Ranim\deepfake\checkpoints\v5\eval")
DOCS = Path(__file__).resolve().parent.parent / "docs"

rows = list(csv.DictReader(open(EVAL / "predictions.csv")))
y = np.array([int(r["label"]) for r in rows])
p = np.array([float(r["prob_fake"]) for r in rows])

fpr, tpr, _ = roc_curve(y, p)
fnr = 1 - tpr
i = int(np.nanargmin(np.abs(fnr - fpr)))
eer = float((fpr[i] + fnr[i]) / 2)
pred = (p > 0.5).astype(int)
tn, fp, fn, tp = confusion_matrix(y, pred).ravel()

metrics = {
    "model_version": "v5",
    "n_test_videos": int(len(y)),
    "threshold": 0.5,
    "accuracy": float(accuracy_score(y, pred)),
    "precision": float(precision_score(y, pred)),
    "recall": float(recall_score(y, pred)),
    "f1": float(f1_score(y, pred)),
    "auc": float(roc_auc_score(y, p)),
    "eer": eer,
    "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
}
(DOCS / "metrics_final.json").write_text(json.dumps(metrics, indent=2))
print(json.dumps(metrics, indent=2))