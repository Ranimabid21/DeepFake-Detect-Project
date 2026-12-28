# Image accuracy (limit)

The model was trained on video sequences only. For an image, the face crop is repeated 20 times, so the LSTM sees no motion. We tested 20 real and 20 fake frames (middle frame of test videos, saved as JPEG).

- Real images classified correctly: 11/20 (55%)
- Fake images classified correctly: 14/20 (70%)
- Overall accuracy: 62%

Image results are therefore indicative only and should not be presented as validated performance.
