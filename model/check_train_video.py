import csv
import requests
from pathlib import Path

ROOT = Path(r"C:\Users\Ranim\Downloads\Celeb-DF-v2")
rows = list(csv.DictReader(open("splits.csv")))

for label in ("fake", "real"):
    train_rows = [x for x in rows if x["label"] == label and x["split"] == "train"][:3]
    for r in train_rows:
        with open(ROOT / r["file"], "rb") as f:
            resp = requests.post("http://localhost:8001/predict",
                                 files={"file": (Path(r["file"]).name, f)})
        d = resp.json()
        print(label, r["file"], "->", d.get("verdict"), d.get("confidence"), "fake prob:", d.get("fake_probability"))