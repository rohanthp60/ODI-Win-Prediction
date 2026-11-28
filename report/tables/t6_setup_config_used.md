# T6 (c) Configurations used by notebooks

| Model              | Innings        | Notebook                    | Config                                                 | Epochs     |
|:-------------------|:---------------|:----------------------------|:-------------------------------------------------------|:-----------|
| Logistic           | First innings  | 11_evaluation_metrics.ipynb | default / run by balls                                 |            |
| Logistic           | First innings  | 12_probability_bins.ipynb   | default                                                |            |
| MLP                | First innings  | 11_evaluation_metrics.ipynb | input_dim=3, mid_dim=32, dropout=0                     | 10 epochs  |
| MLP                | First innings  | 12_probability_bins.ipynb   | input_dim=3, mid_dim=128, dropout=0.0                  | 10 epochs  |
| MLP + batter stats | First innings  | 11_evaluation_metrics.ipynb | batter_dim=4, mid_dim=16, dropout=0.0                  | 10 epochs  |
| MLP + batter stats | First innings  | 12_probability_bins.ipynb   | batter_dim=32, mid_dim=128, dropout=0.0                | 10 epochs  |
| LSTM               | First innings  | 11_evaluation_metrics.ipynb | input_dim=8, hidden_dim=16, mid_dim=64, dropout=0.2    | 100 epochs |
| LSTM               | First innings  | 12_probability_bins.ipynb   | input_dim=16, hidden_dim=128, mid_dim=512, dropout=0.4 | 10 epochs  |
| Logistic           | Second innings | 11_evaluation_metrics.ipynb | default / run by balls                                 |            |
| Logistic           | Second innings | 12_probability_bins.ipynb   | default                                                |            |
| MLP                | Second innings | 11_evaluation_metrics.ipynb | input_dim=3, mid_dim=32, dropout=0                     | 10 epochs  |
| MLP                | Second innings | 12_probability_bins.ipynb   | input_dim=3, mid_dim=64, dropout=0.0                   | 10 epochs  |
| MLP + batter stats | Second innings | 11_evaluation_metrics.ipynb | batter_dim=16, mid_dim=64, dropout=0.0                 | 10 epochs  |
| MLP + batter stats | Second innings | 12_probability_bins.ipynb   | batter_dim=64, mid_dim=256, dropout=0.0                | 10 epochs  |
| LSTM               | Second innings | 11_evaluation_metrics.ipynb | input_dim=8, hidden_dim=32, mid_dim=128, dropout=0.4   | 100 epochs |
| LSTM               | Second innings | 12_probability_bins.ipynb   | input_dim=16, hidden_dim=128, mid_dim=512, dropout=0.0 | 10 epochs  |
