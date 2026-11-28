# T2b Log-loss improvement over Logistic (raw) - Second innings

| Model              |   Fold 1 improvement |   Fold 2 improvement |   Fold 3 improvement |   Fold 4 improvement |   Fold 5 improvement |   Mean improvement | Folds better   |
|:-------------------|---------------------:|---------------------:|---------------------:|---------------------:|---------------------:|-------------------:|:---------------|
| MLP                |               0.0139 |               0.0199 |               0.0191 |               0.0153 |               0.021  |             0.0179 | 5/5            |
| MLP + batter stats |               0.0199 |               0.0162 |               0.0264 |               0.0255 |               0.0257 |             0.0227 | 5/5            |
| LSTM               |               0.0109 |               0.0168 |               0.0202 |               0.0126 |               0.0177 |             0.0156 | 5/5            |

Footnote: Raw is the lower-log-loss logistic variant in the first innings; run-by-balls is lower in the second innings. In the second innings, this table is shown for completeness.
