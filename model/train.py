import argparse
import csv
import os
import time
from pathlib import Path

import torch
import torch.nn as nn
from sklearn.metrics import roc_auc_score
from torch.utils.data import DataLoader

from dataset import DeepfakeDataset
from model import DeepfakeNet


def save_atomic(obj, path):
    """Write to a temp file, then rename, so a shutdown mid-save never corrupts the checkpoint."""
    tmp = str(path) + ".tmp"
    torch.save(obj, tmp)
    os.replace(tmp, path)


def run_epoch(model, loader, loss_fn, device, opt=None, scaler=None):
    train = opt is not None
    model.train(train)
    total_loss, n, ys, ps = 0.0, 0, [], []
    with torch.set_grad_enabled(train):
        for x, y in loader:
            x, y = x.to(device, non_blocking=True), y.float().to(device)
            with torch.autocast("cuda"):
                logits, _ = model(x)
                loss = loss_fn(logits.float(), y)
            if train:
                opt.zero_grad(set_to_none=True)
                scaler.scale(loss).backward()
                scaler.step(opt)
                scaler.update()
            total_loss += loss.item() * len(y)
            n += len(y)
            ys += y.cpu().tolist()
            ps += torch.sigmoid(logits.detach().float()).cpu().tolist()
    acc = sum((p > 0.5) == (t > 0.5) for p, t in zip(ps, ys)) / n
    return total_loss / n, acc, roc_auc_score(ys, ps)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=r"C:\Users\Ranim\deepfake\data\processed")
    ap.add_argument("--out", default=r"C:\Users\Ranim\deepfake\checkpoints")
    ap.add_argument("--version", default="v1")
    ap.add_argument("--epochs", type=int, default=15)
    ap.add_argument("--batch-size", type=int, default=4)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--augment", action="store_true")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--unfreeze", action="store_true")
    ap.add_argument("--cnn-lr", type=float, default=1e-5)
    ap.add_argument("--init", default=None)
    ap.add_argument("--workers", type=int, default=0)
    args = ap.parse_args()

    device = "cuda"
    out = Path(args.out) / args.version
    out.mkdir(parents=True, exist_ok=True)

    train_ds = DeepfakeDataset(args.root, "train", augment=args.augment)
    val_ds = DeepfakeDataset(args.root, "val")
    train_dl = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True,
                          num_workers=args.workers, persistent_workers=args.workers > 0, pin_memory=True)
    val_dl = DataLoader(val_ds, batch_size=8, shuffle=False,
                        num_workers=args.workers, persistent_workers=args.workers > 0, pin_memory=True)

    model = DeepfakeNet(freeze_cnn=not args.unfreeze).to(device)
    if args.init:
        model.load_state_dict(torch.load(args.init, map_location=device, weights_only=True)["model"])
    cnn_params = [p for p in model.cnn.parameters() if p.requires_grad]
    head_params = [p for n, p in model.named_parameters() if not n.startswith("cnn.") and p.requires_grad]
    groups = [{"params": head_params, "lr": args.lr}]
    if cnn_params:
        groups.append({"params": cnn_params, "lr": args.cnn_lr})
    opt = torch.optim.Adam(groups)
    scaler = torch.amp.GradScaler("cuda")
    loss_fn = nn.BCEWithLogitsLoss()

    start_epoch, best_auc = 1, 0.0
    last_path, best_path, log_path = out / "last.pt", out / "best.pt", out / "log.csv"

    if args.resume and last_path.exists():
        ck = torch.load(last_path, map_location=device, weights_only=True)
        model.load_state_dict(ck["model"])
        opt.load_state_dict(ck["opt"])
        scaler.load_state_dict(ck["scaler"])
        start_epoch, best_auc = ck["epoch"] + 1, ck["best_auc"]
        print(f"resumed from epoch {ck['epoch']} (best val AUC {best_auc:.4f})")
    elif args.resume:
        print("no checkpoint found, starting from scratch")

    if not log_path.exists():
        with open(log_path, "w", newline="") as f:
            csv.writer(f).writerow(["epoch", "train_loss", "train_acc", "train_auc",
                                    "val_loss", "val_acc", "val_auc", "seconds"])

    for epoch in range(start_epoch, args.epochs + 1):
        t0 = time.time()
        tr = run_epoch(model, train_dl, loss_fn, device, opt, scaler)
        va = run_epoch(model, val_dl, loss_fn, device)
        secs = time.time() - t0
        print(f"epoch {epoch:2d}/{args.epochs}  "
              f"train loss {tr[0]:.4f} acc {tr[1]:.2f} auc {tr[2]:.3f} | "
              f"val loss {va[0]:.4f} acc {va[1]:.2f} auc {va[2]:.3f} | {secs:.0f}s")

        with open(log_path, "a", newline="") as f:
            csv.writer(f).writerow([epoch, *[round(v, 4) for v in tr], *[round(v, 4) for v in va], round(secs)])

        if va[2] > best_auc:
            best_auc = va[2]
            save_atomic({"model": model.state_dict(), "epoch": epoch, "val_auc": va[2],
                         "model_version": args.version}, best_path)
            print(f"  new best val AUC {best_auc:.4f} -> best.pt")

        save_atomic({"model": model.state_dict(), "opt": opt.state_dict(),
                     "scaler": scaler.state_dict(), "epoch": epoch, "best_auc": best_auc,
                     "model_version": args.version}, last_path)


if __name__ == "__main__":
    main()