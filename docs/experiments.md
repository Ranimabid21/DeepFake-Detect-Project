| Version | What changed                                                         | Val AUC | Test AUC | Test EER | Test acc @0.5 |
| ------- | -------------------------------------------------------------------- | ------- | -------- | -------- | ------------- |
| v1      | frozen ResNeXt50 + LSTM (510 training videos)                        | 0.7956  | 0.6656   | 0.3876   | 0.607         |
| v2      | + augmentation                                                       |         |          |          |               |
| v3      | + fine-tuned CNN                                                     |         |          |          |               |
| v4      | frozen CNN + augmentation, clean balanced data (1189 training videos) | 0.7506  | 0.6628   | 0.3989   | 0.618         |
| v5      | + fine-tuned CNN, starting from v4 (training now)                    |         |          |          |               |