import os
import cv2
import torch
from facenet_pytorch import MTCNN

device = "cuda" if torch.cuda.is_available() else "cpu"
print("device:", device)

if not os.path.exists("test.mp4"):
    raise SystemExit("test.mp4 not found in this folder")

cap = cv2.VideoCapture("test.mp4")
print("frames:", int(cap.get(cv2.CAP_PROP_FRAME_COUNT)), "fps:", cap.get(cv2.CAP_PROP_FPS))
ok, frame = cap.read()
print("frame read:", ok)
if not ok:
    raise SystemExit("could not read the video")

mtcnn = MTCNN(device=device)
boxes, _ = mtcnn.detect(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
print("boxes:", boxes)