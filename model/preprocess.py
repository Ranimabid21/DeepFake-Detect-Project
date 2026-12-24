import csv, sys, warnings
from pathlib import Path
import cv2, numpy as np, torch
from facenet_pytorch import MTCNN
from tqdm import tqdm

warnings.filterwarnings("ignore")
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
mtcnn = MTCNN(device=DEVICE)
N_FRAMES, SIZE, MARGIN, MAX_W, MIN_FACES = 20, 112, 0.15, 640, 10

def extract_frames(path, n=N_FRAMES):
    cap = cv2.VideoCapture(str(path))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frames = []
    if total > 0:
        for i in np.linspace(0, total - 1, n).astype(int):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
            ok, f = cap.read()
            if ok:
                frames.append(f)
    cap.release()
    return frames

def crop_face(frame):
    h, w = frame.shape[:2]
    scale = MAX_W / w if w > MAX_W else 1.0
    small = cv2.resize(frame, (int(w * scale), int(h * scale))) if scale < 1 else frame
    boxes, _ = mtcnn.detect(cv2.cvtColor(small, cv2.COLOR_BGR2RGB))
    if boxes is None:
        return None
    areas = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
    x1, y1, x2, y2 = boxes[int(np.argmax(areas))] / scale
    bw, bh = x2 - x1, y2 - y1
    x1, y1 = max(0, int(x1 - MARGIN * bw)), max(0, int(y1 - MARGIN * bh))
    x2, y2 = min(w, int(x2 + MARGIN * bw)), min(h, int(y2 + MARGIN * bh))
    if x2 <= x1 or y2 <= y1:
        return None
    face = cv2.cvtColor(frame[y1:y2, x1:x2], cv2.COLOR_BGR2RGB)
    return cv2.resize(face, (SIZE, SIZE))

def process_video(path):
    faces = [c for c in (crop_face(f) for f in extract_frames(path)) if c is not None]
    if len(faces) < MIN_FACES:
        return None
    faces += [faces[-1]] * (N_FRAMES - len(faces))
    return np.stack(faces).astype(np.uint8)
def process_image(path):
    """Read an image, crop the face, repeat it 20 times -> (20, 112, 112, 3) uint8, or None."""
    img = cv2.imread(str(path))
    if img is None:
        return None
    face = crop_face(img)
    if face is None:
        return None
    return np.stack([face] * N_FRAMES)

def main(csv_path, video_root, out_root, limit=None):
    rows = list(csv.DictReader(open(csv_path)))
    if limit:
        rows = rows[:limit]
    failed = []
    for r in tqdm(rows):
        name = r["file"].replace("/", "__").replace(".mp4", ".npy")
        dst = Path(out_root) / r["split"] / r["label"] / name
        if dst.exists():
            continue
        arr = process_video(Path(video_root) / r["file"])
        if arr is None:
            failed.append(r["file"])
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        np.save(dst, arr)
    Path("failed.txt").write_text("\n".join(failed))
    print("done, failed:", len(failed))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else None)