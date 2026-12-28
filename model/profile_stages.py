import os
import statistics
import sys
import time

import numpy as np
import torch

from dataset import MEAN, STD
from model import DeepfakeNet
from preprocess import DEVICE, crop_face, extract_frames

path = sys.argv[1]
ckpt = sys.argv[2] if len(sys.argv) > 2 else r"C:\Users\Ranim\deepfake\checkpoints\v5\best.pt"
RUNS = 3

model = DeepfakeNet().to(DEVICE)
model.load_state_dict(torch.load(ckpt, map_location=DEVICE, weights_only=True)["model"])
model.eval()
print(f"device: {DEVICE}   torch threads: {torch.get_num_threads()} of {os.cpu_count()} cpus")


def sync():
    if DEVICE == "cuda":
        torch.cuda.synchronize()


def one_run():
    t = {}
    t0 = time.perf_counter()
    frames = extract_frames(path)
    t["frame extraction"] = time.perf_counter() - t0

    t0 = time.perf_counter()
    faces = [c for c in (crop_face(f) for f in frames) if c is not None]
    t["face detection"] = time.perf_counter() - t0
    faces += [faces[-1]] * (20 - len(faces))

    x = torch.from_numpy(np.stack(faces)).permute(0, 3, 1, 2).float() / 255
    x = ((x - MEAN) / STD).unsqueeze(0).to(DEVICE)
    with torch.inference_mode(), torch.autocast(device_type=DEVICE, enabled=(DEVICE == "cuda")):
        sync(); t0 = time.perf_counter()
        f = model.cnn(x.flatten(0, 1)).flatten(1).view(1, 20, -1)
        sync(); t["ResNeXt features"] = time.perf_counter() - t0

        t0 = time.perf_counter()
        h, _ = model.lstm(f)
        model.fc(h)
        sync(); t["LSTM + head"] = time.perf_counter() - t0
    return t


one_run()  # warm-up, not counted
results = [one_run() for _ in range(RUNS)]
total = 0.0
for k in results[0]:
    m = statistics.mean(r[k] for r in results)
    total += m
    print(f"{k:20s} {m:6.2f} s")
print(f"{'TOTAL':20s} {total:6.2f} s   (mean of {RUNS} runs)")