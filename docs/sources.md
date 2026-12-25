Environment: Python 3.11, Windows, RTX 3050 (6 GB), driver CUDA 12.6
pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu124
pip install opencv-python numpy pandas scikit-learn matplotlib pillow requests tqdm
pip install facenet-pytorch==2.6.0 --no-deps
## Base repository
URL: https://github.com/Ranimabid21/DeepFake-Detect-Project  (README checked)
License: TODO (see the LICENSE file; none mentioned in the README)

## What the README tells us
- Python 3.11 or 3.12 required; 3.13+ not supported by TensorFlow
- Stack: TensorFlow, Keras, OpenCV, installed from requirements.txt
- Windows PowerShell setup with a .venv environment

## Files to reuse
TODO: frame extraction, face crop, dataset class, model class, training loop

## Broken or missing (from the README)
- No dataset download or preparation instructions
- No training or evaluation instructions, no model file or download link
- No project structure or file list
- No license mentioned
- requirements.txt content not shown, so versions are unknown
Rössler et al., "FaceForensics++: Learning to Detect Manipulated Facial Images", ICCV 2019
"Celeb-DF: A Large-scale Challenging Dataset for DeepFake Forensics",