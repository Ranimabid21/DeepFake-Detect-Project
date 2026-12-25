import csv, random
from collections import Counter
from pathlib import Path

ROOT = Path(r"C:\Users\Ranim\Downloads\Celeb-DF-v2")
N_PER_CLASS = 700
VAL_FRACTION = 0.15
random.seed(42)

test_listed = set()
with open(ROOT / "List_of_testing_videos.txt") as f:
    for line in f:
        parts = line.split()
        if parts:
            test_listed.add(parts[-1].replace("\\", "/"))

def rel(p):
    return p.relative_to(ROOT).as_posix()

real = sorted(rel(p) for d in ("Celeb-real", "YouTube-real") for p in (ROOT / d).glob("*.mp4"))
fake = sorted(rel(p) for p in (ROOT / "Celeb-synthesis").glob("*.mp4"))

test_real = [v for v in real if v in test_listed]
test_fake = [v for v in fake if v in test_listed]
pool_real = [v for v in real if v not in test_listed]
pool_fake = [v for v in fake if v not in test_listed]

n_test = min(len(test_real), len(test_fake))
test_real = random.sample(test_real, n_test)
test_fake = random.sample(test_fake, n_test)

n = min(N_PER_CLASS, len(pool_real), len(pool_fake))
train_real = random.sample(pool_real, n)
train_fake = random.sample(pool_fake, n)

rows = []
for label, vids in (("real", train_real), ("fake", train_fake)):
    k = int(len(vids) * VAL_FRACTION)
    for i, v in enumerate(vids):
        rows.append((v, label, "val" if i < k else "train"))
for label, vids in (("real", test_real), ("fake", test_fake)):
    rows += [(v, label, "test") for v in vids]

with open("splits.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "label", "split"])
    w.writerows(rows)

print(Counter((r[2], r[1]) for r in rows))