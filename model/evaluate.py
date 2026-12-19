import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from sklearn.metrics import confusion_matrix, roc_auc_score, roc_curve
from torch.utils.data import DataLoader

from dataset import DeepfakeDataset
from model import DeepfakeNet


def predict(model, ds, device):
    dl = DataLoader(ds, batch_size=8, shuffle=False, num_workers=2)
    ys, ps, frames = [], [], []
    model.eval()
    with torch.no_grad():
        for x, y in dl:
            with torch.autocast("cuda"):
                v, f = model(x.to(device))
            ps += torch.sigmoid(v.float()).cpu().tolist()
            frames += torch.sigmoid(f.float()).cpu().tolist()
            ys += y.tolist()
    return np.array(ys), np.array(ps), np.array(frames)


def eer_and_threshold(y, p):
    fpr, tpr, thr = roc_curve(y, p)
    fnr = 1 - tpr
    i = int(np.argmin(np.abs(fnr - fpr)))
    return float((fpr[i] + fnr[i]) / 2), float(thr[i])


def plot_confusion(cm, path, title):
    fig, ax = plt.subplots(figsize=(4, 4))
    ax.imshow(cm, cmap="Blues")
    for (i, j), v in np.ndenumerate(cm):
        ax.text(j, i, str(v), ha="center", va="center", fontsize=14,
                color="white" if v > cm.max() / 2 else "black")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["real", "fake"])
    ax.set_yticks([0, 1]); ax.set_yticklabels(["real", "fake"])
    ax.set_xlabel("predicted"); ax.set_ylabel("true"); ax.set_title(title)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=r"C:\Users\Ranim\deepfake\data\processed")
    ap.add_argument("--ckpt", default=r"C:\Users\Ranim\deepfake\checkpoints\v1\best.pt")
    args = ap.parse_args()

    device = "cuda"
    ck = torch.load(args.ckpt, map_location=device, weights_only=True)
    model = DeepfakeNet().to(device)
    model.load_state_dict(ck["model"])
    out = Path(args.ckpt).parent / "eval"
    out.mkdir(exist_ok=True)
    print(f"model {ck['model_version']}, epoch {ck['epoch']}, val AUC at save {ck['val_auc']:.4f}")

    val_ds = DeepfakeDataset(args.root, "val")
    test_ds = DeepfakeDataset(args.root, "test")
    yv, pv, _ = predict(model, val_ds, device)
    yt, pt, ft = predict(model, test_ds, device)

    val_eer, thr = eer_and_threshold(yv, pv)
    test_auc = float(roc_auc_score(yt, pt))
    test_eer, _ = eer_and_threshold(yt, pt)
    acc05 = float(((pt > 0.5) == yt).mean())
    accthr = float(((pt > thr) == yt).mean())
    cm = confusion_matrix(yt, pt > thr)

    print(f"val  AUC {roc_auc_score(yv, pv):.4f}  EER {val_eer:.4f}  threshold {thr:.3f}")
    print(f"test AUC {test_auc:.4f}  EER {test_eer:.4f}")
    print(f"test accuracy @0.5 {acc05:.3f}   @val threshold {accthr:.3f}")
    print("confusion matrix (rows true real/fake, cols predicted real/fake):")
    print(cm)

    fpr, tpr, _ = roc_curve(yt, pt)
    fig, ax = plt.subplots(figsize=(4.5, 4.5))
    ax.plot(fpr, tpr, label=f"AUC = {test_auc:.3f}")
    ax.plot([0, 1], [0, 1], "--", color="grey")
    ax.set_xlabel("false positive rate"); ax.set_ylabel("true positive rate")
    ax.set_title("ROC curve, test set"); ax.legend(loc="lower right")
    fig.tight_layout(); fig.savefig(out / "roc.png", dpi=150); plt.close(fig)

    plot_confusion(cm, out / "confusion.png", f"Test set, threshold {thr:.2f}")

    # per-frame confidence curves: 2 real and 2 fake test videos
    real_idx = [i for i, (_, y) in enumerate(test_ds.items) if y == 0][:2]
    fake_idx = [i for i, (_, y) in enumerate(test_ds.items) if y == 1][:2]
    fig, axes = plt.subplots(1, 4, figsize=(14, 3), sharey=True)
    for ax, i in zip(axes, real_idx + fake_idx):
        ax.plot(range(1, ft.shape[1] + 1), ft[i], marker="o", ms=3)
        ax.axhline(thr, ls="--", color="grey")
        ax.set_ylim(0, 1)
        ax.set_title(f"{'real' if yt[i] == 0 else 'fake'}, video score {pt[i]:.2f}")
        ax.set_xlabel("frame")
    axes[0].set_ylabel("P(fake)")
    fig.tight_layout(); fig.savefig(out / "frame_curves.png", dpi=150); plt.close(fig)

    with open(out / "predictions.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "label", "prob_fake"])
        for (path, y), p in zip(test_ds.items, pt):
            w.writerow([path.name, y, round(float(p), 4)])

    with open(out / "results.json", "w") as f:
        json.dump({"model_version": ck["model_version"], "epoch": ck["epoch"],
                   "test_auc": test_auc, "test_eer": test_eer, "threshold": thr,
                   "acc_at_0.5": acc05, "acc_at_val_threshold": accthr,
                   "confusion_matrix": cm.tolist()}, f, indent=2)
    print("saved to", out)


if __name__ == "__main__":
    main()