from pathlib import Path

import torch

a = torch.load(r"C:\Users\Ranim\deepfake\checkpoints\v5\best.pt", map_location="cpu")
b = torch.load(Path(__file__).resolve().parent.parent / "inference" / "model" / "final.pt",
               map_location="cpu")


def same(x, y):
    if isinstance(x, dict):
        return x.keys() == y.keys() and all(same(x[k], y[k]) for k in x)
    if torch.is_tensor(x):
        return torch.equal(x, y)
    return x == y


bad = [k for k in b if not same(a[k], b[k])]
print("keys kept:", list(b.keys()))
print("differences:", bad or "none")