import csv
from pathlib import Path

import cv2
import requests

ROOT = Path(r"C:\Users\Ranim\Downloads\Celeb-DF-v2")
OUT = Path(r"C:\Users\Ranim\deepfake\data\image_test")
DOCS = Path(__file__).resolve().parent.parent / "docs"
N = 20

rows = [r for r in csv.DictReader(open("splits.csv")) if r["split"] == "test"]
results = {"real": [], "fake": []}

for label in ("real", "fake"):
    (OUT / label).mkdir(parents=True, exist_ok=True)
    sel = [x for x in rows if x["label"] == label]
    step = max(1, len(sel) // N)
    for r in sel[::step][:N]:
        cap = cv2.VideoCapture(str(ROOT / r["file"]))
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.set(cv2.CAP_PROP_POS_FRAMES, total // 2)
        ok, frame = cap.read()
        cap.release()
        if not ok:
            continue
        img_path = OUT / label / (Path(r["file"]).stem + ".jpg")
        cv2.imwrite(str(img_path), frame)
        with open(img_path, "rb") as f:
            resp = requests.post("http://localhost:8001/predict", files={"file": (img_path.name, f)})
        if resp.status_code != 200:
            print(label, img_path.name, "->", resp.status_code, resp.text)
            continue
        verdict = resp.json()["verdict"]
        results[label].append(verdict == label)
        print(label, img_path.name, "->", verdict)


def rate(v):
    return sum(v) / len(v) if v else float("nan")


real_acc, fake_acc = rate(results["real"]), rate(results["fake"])
both = results["real"] + results["fake"]
summary = (
    "# Image accuracy (limit)\n\n"
    "The model was trained on video sequences only. For an image, the face crop is repeated 20 times, "
    "so the LSTM sees no motion. We tested 20 real and 20 fake frames (middle frame of test videos, saved as JPEG).\n\n"
    f"- Real images classified correctly: {sum(results['real'])}/{len(results['real'])} ({real_acc:.0%})\n"
    f"- Fake images classified correctly: {sum(results['fake'])}/{len(results['fake'])} ({fake_acc:.0%})\n"
    f"- Overall accuracy: {rate(both):.0%}\n\n"
    "Image results are therefore indicative only and should not be presented as validated performance.\n"
)
(DOCS / "metrics_images.md").write_text(summary, encoding="utf-8")
print(summary)