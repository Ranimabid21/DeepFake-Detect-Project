from torch.utils.data import DataLoader
from dataset import DeepfakeDataset

ROOT = r"C:\Users\Ranim\deepfake\data\processed"

if __name__ == "__main__":
    for split in ("train", "val", "test"):
        ds = DeepfakeDataset(ROOT, split)
        n_real = sum(1 for _, y in ds.items if y == 0)
        print(split, "videos:", len(ds), "real:", n_real, "fake:", len(ds) - n_real)

    loader = DataLoader(DeepfakeDataset(ROOT, "train"), batch_size=4, shuffle=True, num_workers=0)
    x, y = next(iter(loader))
    print("batch shape:", tuple(x.shape))
    print("labels:", y.tolist())
    print("mean:", round(float(x.mean()), 3), "std:", round(float(x.std()), 3))