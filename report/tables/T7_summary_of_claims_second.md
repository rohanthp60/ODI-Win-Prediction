# T7 Summary of claims - Second innings

| Model              | Compared with           |   Log-loss mean improvement | Log-loss folds better   |   AUC mean improvement | AUC folds better   |   Accuracy mean improvement | Accuracy folds better   |
|:-------------------|:------------------------|----------------------------:|:------------------------|-----------------------:|:-------------------|----------------------------:|:------------------------|
| MLP                | Logistic (run-by-balls) |                      0.0091 | 5/5                     |                 0.0035 | 5/5                |                     -0.0005 | 3/5                     |
| MLP + batter stats | Logistic (run-by-balls) |                      0.0139 | 5/5                     |                 0.0054 | 5/5                |                      0.004  | 5/5                     |
| LSTM               | Logistic (run-by-balls) |                      0.0068 | 4/5                     |                 0.0008 | 3/5                |                     -0.0011 | 2/5                     |
