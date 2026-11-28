# T6 (b) Fixed configurations

| Model                   | Innings        | Fixed config                                         |   Epochs |
|:------------------------|:---------------|:-----------------------------------------------------|---------:|
| Logistic (run-by-balls) | First innings  | Run by Balls                                         |          |
| MLP                     | First innings  | mid_dim=32, dropout=0                                |       10 |
| MLP + batter stats      | First innings  | batter_dim=4, mid_dim=16, dropout=0                  |       10 |
| LSTM                    | First innings  | input_dim=8, hidden_dim=16, mid_dim=64, dropout=0.2  |      100 |
| Logistic (run-by-balls) | Second innings | Run by Balls                                         |          |
| MLP                     | Second innings | mid_dim=32, dropout=0                                |       10 |
| MLP + batter stats      | Second innings | batter_dim=16, mid_dim=64, dropout=0                 |       10 |
| LSTM                    | Second innings | input_dim=8, hidden_dim=32, mid_dim=128, dropout=0.4 |      100 |
