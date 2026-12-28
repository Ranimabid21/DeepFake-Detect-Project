from pathlib import Path

import torch

SRC = Path(r"C:\Users\Ranim\deepfake\checkpoints\v5\best.pt")
DST = Path(__file__).resolve().parent.parent / "inference" / "model" / "final.pt"
DST.parent.mkdir(parents=True, exist_ok=True)

ck = torch.load(SRC, map_location="cpu")
print("keys:", list(ck.keys()) if isinstance(ck, dict) else type(ck))
if isinstance(ck, dict):
    for k in ("opt", "optimizer", "scaler"):
        ck.pop(k, None)
torch.save(ck, DST)
print(f"{SRC.stat().st_size / 1e6:.0f} MB -> {DST.stat().st_size / 1e6:.0f} MB  ({DST})")