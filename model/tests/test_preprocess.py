import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from preprocess import process_image, process_video  # noqa: E402

SAMPLE = HERE / "test.mp4"


def test_process_video_shape():
    faces = process_video(str(SAMPLE))
    assert faces is not None
    assert faces.shape == (20, 112, 112, 3)
    assert faces.dtype == np.uint8


def test_process_image_from_video_frame(tmp_path):
    cap = cv2.VideoCapture(str(SAMPLE))
    ok, frame = cap.read()
    cap.release()
    assert ok
    p = tmp_path / "frame.png"
    cv2.imwrite(str(p), frame)
    faces = process_image(str(p))
    assert faces is not None
    assert faces.shape == (20, 112, 112, 3)


def test_blank_image_returns_none(tmp_path):
    p = tmp_path / "blank.png"
    cv2.imwrite(str(p), np.zeros((300, 300, 3), dtype=np.uint8))
    assert process_image(str(p)) is None


def test_missing_file_returns_none():
    assert process_image("does_not_exist.jpg") is None