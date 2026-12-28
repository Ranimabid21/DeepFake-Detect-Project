import json
from pathlib import Path

import torch

ROOT = Path(r"C:\Users\Ranim\deepfake\checkpoints")
print("| Version | Best epoch | Val AUC | Test AUC | Test EER | Test acc @0.5 |")
print("|---|---|---|---|---|---|")
for v in ["v1", "v2", "v3", "v4", "v5"]:
    res, ck = ROOT / v / "eval" / "results.json", ROOT / v / "best.pt"
    if not res.exists() or not ck.exists():
        print(f"| {v} | | | | | not evaluated yet |")
        continue
    r = json.loads(res.read_text())
    val = torch.load(ck, map_location="cpu", weights_only=True)["val_auc"]
    print(f"| {v} | {r['epoch']} | {val:.4f} | {r['test_auc']:.4f} | {r['test_eer']:.4f} | {r['acc_at_0.5']:.3f} |")