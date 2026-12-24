import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import requests
from pathlib import Path

ROOT = Path(r"C:\Users\Ranim\Downloads\Celeb-DF-v2")
lines = (ROOT / "List_of_testing_videos.txt").read_text().splitlines()
fakes = [l.split()[-1] for l in lines if "Celeb-synthesis" in l][:5]
reals = [l.split()[-1] for l in lines if "Celeb-real" in l][:3]

fig, axes = plt.subplots(2, 4, figsize=(16, 6), sharey=True)
panels = [(v, "fake") for v in fakes] + [(v, "real") for v in reals]
for ax, (rel, kind) in zip(axes.flat, panels):
    with open(ROOT / rel, "rb") as f:
        r = requests.post("http://localhost:8001/predict", files={"file": (Path(rel).name, f)})
    if r.status_code != 200:
        print(rel, "->", r.status_code, r.text)
        continue
    d = r.json()
    above = sum(s > 0.5 for s in d["frame_scores"]) / len(d["frame_scores"])
    print(f"{kind:4s} {Path(rel).name:22s} verdict {d['verdict']:4s} conf {d['confidence']:.2f}  frames>0.5: {above:.0%}")
    ax.plot(d["frame_times"], d["frame_scores"], marker="o", ms=3)
    ax.axhline(0.5, ls="--", color="grey")
    ax.set_ylim(0, 1)
    ax.set_title(f"{kind}: {d['verdict']} ({d['confidence']:.2f})", fontsize=10)
    ax.set_xlabel("seconds")
fig.tight_layout()
fig.savefig("curves_check.png", dpi=150)
print("saved curves_check.png")