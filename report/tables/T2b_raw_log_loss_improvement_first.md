# T2b Log-loss improvement over Logistic (raw) - First innings

| Model              |   Fold 1 improvement |   Fold 2 improvement |   Fold 3 improvement |   Fold 4 improvement |   Fold 5 improvement |   Mean improvement | Folds better   |
|:-------------------|---------------------:|---------------------:|---------------------:|---------------------:|---------------------:|-------------------:|:---------------|
| MLP                |               0.0015 |               0.0042 |               0.0021 |               0.0014 |               0.0014 |             0.0021 | 5/5            |
| MLP + batter stats |               0.0018 |               0.0031 |               0.0003 |              -0.001  |               0.0011 |             0.0011 | 4/5            |
| LSTM               |              -0.0009 |              -0.0021 |               0.0017 |              -0.0011 |               0.0012 |            -0.0003 | 2/5            |

Footnote: Raw is the lower-log-loss logistic variant in the first innings; run-by-balls is lower in the second innings. In the second innings, this table is shown for completeness.
