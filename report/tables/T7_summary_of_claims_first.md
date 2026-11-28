# T7 Summary of claims - First innings

| Model              | Compared with           |   Log-loss mean improvement | Log-loss folds better   |   AUC mean improvement | AUC folds better   |   Accuracy mean improvement | Accuracy folds better   |
|:-------------------|:------------------------|----------------------------:|:------------------------|-----------------------:|:-------------------|----------------------------:|:------------------------|
| MLP                | Logistic (run-by-balls) |                      0.0109 | 5/5                     |                 0.0096 | 5/5                |                      0.0057 | 5/5                     |
| MLP                | Logistic (raw)          |                      0.0021 | 5/5                     |                        |                    |                             |                         |
| MLP + batter stats | Logistic (run-by-balls) |                      0.0098 | 5/5                     |                 0.0092 | 5/5                |                      0.0048 | 4/5                     |
| MLP + batter stats | Logistic (raw)          |                      0.0011 | 4/5                     |                        |                    |                             |                         |
| LSTM               | Logistic (run-by-balls) |                      0.0085 | 5/5                     |                 0.0051 | 5/5                |                      0.002  | 3/5                     |
| LSTM               | Logistic (raw)          |                     -0.0003 | 2/5                     |                        |                    |                             |                         |
