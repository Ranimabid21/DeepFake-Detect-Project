from pathlib import Path
import numpy as np
import torch
from torch.utils.data import Dataset

MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
LABELS = {"real": 0, "fake": 1}


class DeepfakeDataset(Dataset):
    """Face sequences saved by preprocess.py: root/<split>/<real|fake>/*.npy"""

    def __init__(self, root, split, augment=False):
        self.items = []
        for label, y in LABELS.items():
            folder = Path(root) / split / label
            for p in sorted(folder.glob("*.npy")):
                self.items.append((p, y))
        if not self.items:
            raise RuntimeError(f"No .npy files found for split '{split}' in {root}")
        self.augment = augment

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        path, y = self.items[i]
        x = np.load(path)                                          # (20, 112, 112, 3) uint8
        x = torch.from_numpy(x).permute(0, 3, 1, 2).float() / 255  # (20, 3, 112, 112)
        if self.augment:
            if torch.rand(1).item() < 0.5:
                x = torch.flip(x, dims=[3])                        # same flip for all 20 frames
            b = 0.8 + 0.4 * torch.rand(1).item()                   # brightness 0.8 to 1.2
            c = 0.8 + 0.4 * torch.rand(1).item()                   # contrast 0.8 to 1.2
            m = x.mean()
            x = (((x - m) * c + m) * b).clamp(0, 1)                           # same flip for all 20 frames
        x = (x - MEAN) / STD
        return x, y