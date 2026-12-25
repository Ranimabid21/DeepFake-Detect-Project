import torch
import torch.nn as nn
from dataset import DeepfakeDataset
from model import DeepfakeNet

ROOT = r"C:\Users\Ranim\deepfake\data\processed"
device = "cuda"

ds = DeepfakeDataset(ROOT, "train")
real = [i for i, (_, y) in enumerate(ds.items) if y == 0][:8]
fake = [i for i, (_, y) in enumerate(ds.items) if y == 1][:8]
idx = real + fake
xs = torch.stack([ds[i][0] for i in idx])                    # (16, 20, 3, 112, 112)
ys = torch.tensor([ds[i][1] for i in idx]).float()

model = DeepfakeNet().to(device)
opt = torch.optim.Adam([p for p in model.parameters() if p.requires_grad], lr=1e-3)
loss_fn = nn.BCEWithLogitsLoss()
scaler = torch.amp.GradScaler("cuda")

for epoch in range(1, 31):
    model.train()
    perm = torch.randperm(len(idx))
    total_loss, correct = 0.0, 0
    for b in range(0, len(idx), 4):
        j = perm[b:b + 4]
        x, y = xs[j].to(device), ys[j].to(device)
        opt.zero_grad()
        with torch.autocast("cuda"):
            video_logits, _ = model(x)
            loss = loss_fn(video_logits.float(), y)
        scaler.scale(loss).backward()
        scaler.step(opt)
        scaler.update()
        total_loss += loss.item() * len(j)
        correct += ((video_logits > 0).float() == y).sum().item()
    print(f"epoch {epoch:2d}  loss {total_loss / len(idx):.4f}  acc {correct / len(idx):.2f}")