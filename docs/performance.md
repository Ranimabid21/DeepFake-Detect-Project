| Stage            | GPU (s)                         | CPU (s) |
| ---------------- | ------------------------------- | ------- |
| Frame extraction |                                 |         |
| Face detection   |                                 |         |
| ResNeXt features |                                 |         |
| LSTM + head      |                                 |         |
| Total            |                                 |         |
| Stage            | CPU (s), YouTube-real/00143.mp4 |
| ---              | ---                             |
| Frame extraction | 0.14                            |
| Face detection   | 1.21                            |
| ResNeXt features | 0.27                            |
| LSTM + head      | 0.01                            |
| Total            | 1.62                            |

Own video test.mp4 (12.8 s) through the running service on GPU: 2.62 s (processing_seconds).
Own video test.mp4 on CPU only: [fill from profile_stages.py].

The pipeline analyzes 20 evenly spaced frames whatever the video length. Longer videos add only decoding time.
CPU: 12 logical processors, 8 torch threads. No optimization was needed; the spec's "a few tens of seconds" is met with a wide margin.
| Stage | GPU (s) | CPU (s) |
|---|---|---|
| Frame extraction | [GPU run] | 0.14 |
| Face detection | [GPU run] | 1.21 |
| ResNeXt features | [GPU run] | 0.27 |
| LSTM + head | [GPU run] | 0.01 |
| Total | [GPU run] | 1.62 |

Video: YouTube-real/00143.mp4. The pipeline analyzes 20 evenly spaced frames whatever the video length.
CPU: 12 logical processors, 8 torch threads. No optimization was needed.
30-second phone clip through the service: [processing_seconds from step 2].