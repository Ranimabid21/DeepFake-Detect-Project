import torch
import torch.nn as nn
from torchvision import models


class DeepfakeNet(nn.Module):
    """ResNeXt50 (per-frame features) -> LSTM (over time) -> one logit per frame."""

    def __init__(self, hidden=512, freeze_cnn=True, dropout=0.3):
        super().__init__()
        backbone = models.resnext50_32x4d(weights=models.ResNeXt50_32X4D_Weights.IMAGENET1K_V2)
        self.cnn = nn.Sequential(*list(backbone.children())[:-1])  # up to global avg pool
        self.freeze_cnn = freeze_cnn
        if freeze_cnn:
            for p in self.cnn.parameters():
                p.requires_grad = False
        self.lstm = nn.LSTM(2048, hidden, batch_first=True)
        self.drop = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden, 1)

    def train(self, mode=True):
        super().train(mode)
        if self.freeze_cnn:
            self.cnn.eval()  # keep BatchNorm statistics fixed while the CNN is frozen
        return self

    def forward(self, x):
        # x: (B, T, 3, H, W)
        B, T = x.shape[:2]
        x = x.flatten(0, 1)                          # (B*T, 3, H, W)
        if self.freeze_cnn:
            with torch.no_grad():
                f = self.cnn(x)
        else:
            f = self.cnn(x)
        f = f.flatten(1).view(B, T, -1)              # (B, T, 2048)
        h, _ = self.lstm(f)                          # (B, T, hidden)
        frame_logits = self.fc(self.drop(h)).squeeze(-1)  # (B, T)
        video_logits = frame_logits.mean(dim=1)      # (B,)
        return video_logits, frame_logits


if __name__ == "__main__":
    m = DeepfakeNet()
    v, f = m(torch.randn(2, 20, 3, 112, 112))
    print("video logits:", tuple(v.shape), "frame logits:", tuple(f.shape))
    total = sum(p.numel() for p in m.parameters())
    trainable = sum(p.numel() for p in m.parameters() if p.requires_grad)
    print("params:", total, "trainable:", trainable)