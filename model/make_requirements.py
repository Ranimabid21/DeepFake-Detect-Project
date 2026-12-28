from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

PKGS = ["fastapi", "uvicorn", "python-multipart", "numpy", "pillow", "requests", "tqdm"]
lines = [f"{p}=={version(p)}" for p in PKGS]

for cand in ("opencv-python", "opencv-python-headless"):
    try:
        lines.append(f"opencv-python-headless=={version(cand)}")
        break
    except PackageNotFoundError:
        pass

out = Path(__file__).resolve().parent.parent / "inference" / "requirements.txt"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("\n".join(lines) + "\n")
print(out.read_text())