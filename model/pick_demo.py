import csv
import shutil
from pathlib import Path

CSV = Path(r"C:\Users\Ranim\deepfake\checkpoints\v5\eval\predictions.csv")
ROOT = Path(r"C:\Users\Ranim\Downloads\Celeb-DF-v2")
OUT = Path(r"C:\Users\Ranim\deepfake\demo")
OUT.mkdir(exist_ok=True)

rows = [(r["file"], int(r["label"]), float(r["prob_fake"])) for r in csv.DictReader(open(CSV))]
fakes = sorted((r for r in rows if r[1] == 1), key=lambda r: -r[2])
reals = sorted((r for r in rows if r[1] == 0), key=lambda r: r[2])

picks = (
    [("fake_caught", r) for r in fakes[:2]]
    + [("real_clear", r) for r in reals[:2]]
    + [("fake_MISSED", r) for r in fakes[-1:]]
    + [("real_FALSEALARM", r) for r in reals[-1:]]
)

for tag, (name, label, p) in picks:
    src = ROOT / name.replace("__", "/").replace(".npy", ".mp4")
    dst = OUT / f"{tag}_p{p:.2f}_{src.name}"
    if src.exists():
        shutil.copy2(src, dst)
        print("OK  ", dst.name)
    else:
        print("MISSING", src)