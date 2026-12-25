import csv
import shutil
from pathlib import Path

PROCESSED = Path(r"C:\Users\Ranim\deepfake\data\processed")
STALE = Path(r"C:\Users\Ranim\deepfake\data\processed_stale")


def key(name):
    name = name.replace("/", "__").replace("\\", "__")
    if name.endswith(".npy"):
        name = name[:-4]
    for ext in (".mp4", ".avi", ".mov"):
        if name.endswith(ext):
            name = name[: -len(ext)]
    return name


expected = set()
for r in csv.DictReader(open("splits.csv")):
    expected.add((r["split"], r["label"], key(r["file"])))

found, moved = set(), 0
for p in PROCESSED.glob("*/*/*.npy"):
    k = (p.parent.parent.name, p.parent.name, key(p.name))
    if k in expected:
        found.add(k)
    else:
        dest = STALE / k[0] / k[1]
        dest.mkdir(parents=True, exist_ok=True)
        shutil.move(str(p), str(dest / p.name))
        moved += 1

print("moved to processed_stale:", moved)
print("expected by splits.csv:", len(expected), " present:", len(found))
print("missing (rerun preprocess.py to create them):", len(expected - found))