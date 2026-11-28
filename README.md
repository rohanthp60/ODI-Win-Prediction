# Cricket Win Prediction

**Research question:** Can match-state and batter-aware neural models improve cricket win prediction over logistic regression across innings and stages of play?

## Headline result

All four models perform similarly overall. In the first innings, the neural gain over raw logistic regression is negligible (log-loss improvement 0.0021 for the MLP), but AUC improvement is consistent across all 5 folds in balls 241–300: +0.0201 for MLP, +0.0197 for MLP + batter stats, and +0.0164 for LSTM. In the second innings, MLP + batter stats is best (log loss 0.3659, AUC 0.9147, accuracy 0.8271) and beats Logistic (run-by-balls) in all 5 folds on all three metrics. The LSTM adds nothing over the MLP.

## Results at a glance

The loss-difference figure shows where the neural models improve on the run-by-balls logistic baseline across each innings.

![Loss difference by ball](report/figures/F3_loss_difference_by_ball.png)

The T1 tables summarize overall results separately for the first and second innings.

### T1 Main results — First innings

| Model                          | log loss        | AUC             | accuracy        |
|:-------------------------------|:----------------|:----------------|:----------------|
| Logistic (run-by-balls)        | 0.6133 ± 0.0079 | 0.7202 ± 0.0116 | 0.6565 ± 0.0092 |
| MLP                            | **0.6025 ± 0.0084** | **0.7298 ± 0.0127** | **0.6622 ± 0.0112** |
| MLP + batter stats             | 0.6035 ± 0.0085 | 0.7293 ± 0.0142 | 0.6613 ± 0.0126 |
| LSTM                           | 0.6049 ± 0.0074 | 0.7252 ± 0.0142 | 0.6585 ± 0.0125 |
| Logistic (raw) — log loss only | 0.6046 ± 0.0083 |                 |                 |

[Markdown table](report/tables/T1_main_results_first.md)

### T1 Main results — Second innings

| Model                          | log loss        | AUC             | accuracy        |
|:-------------------------------|:----------------|:----------------|:----------------|
| Logistic (run-by-balls)        | 0.3798 ± 0.0333 | 0.9092 ± 0.0163 | 0.8230 ± 0.0206 |
| MLP                            | 0.3708 ± 0.0303 | 0.9128 ± 0.0164 | 0.8225 ± 0.0197 |
| MLP + batter stats             | **0.3659 ± 0.0330** | **0.9147 ± 0.0166** | **0.8271 ± 0.0221** |
| LSTM                           | 0.3730 ± 0.0293 | 0.9101 ± 0.0165 | 0.8220 ± 0.0217 |
| Logistic (raw) — log loss only | 0.3886 ± 0.0309 |                 |                 |

[Markdown table](report/tables/T1_main_results_second.md)

The reliability diagram compares predicted probabilities with observed outcomes in each probability bin.

![Reliability diagram](report/figures/F1_reliability_diagram.png)

## Data and method


- Source and split: 3,000+ ODI matches recorded by Cricksheet. They were filtered to remove any match:
    1. Required DLS
    2. Ended in No Result
    3. Involved penalty runs, miscounted overs
    4. Matches involving All Stars XI
Resulted in 2,040 Cricsheet matches; 5-fold cross-validation grouped by match, with 408 held-out matches per fold.
- First innings and second innings were handled separately. 
    1. Non Sequential Models: 
       Each data point was (runs, wickets, balls).
       For the first innings:
       - runs: runs scored
       - wickets: wickets lost
       - balls: balls played
       For the second:
       - runs: runs required
       - wickets: wickets left
       - balls: balls left
       Batter-stats (on_strike, batter1_runs, batter1_balls, batter1_order)
- Label: whether the first-innings batting team wins.
- Logistic regression and MLP use runs, wickets, and balls as match-state inputs; the baseline is the run-by-balls logistic variant.
- MLP + batter stats adds the two current batters’ batting order and runs/balls information, with striker-aware ordering.
- LSTM uses a sequence of runs, wickets, and balls.
- Metrics reported: log loss, AUC, accuracy, and expected calibration error (ECE).

## Limitations

- Only 5 folds are reported; no significance tests or p-values are given.
- Neural configurations were selected using the same held-out folds whose results are reported.
- Classification metrics, calibration, and per-ball results come from separate runs on identical folds.

## Repository guide

| Folder | Contents |
|---|---|
| `data/` | Input data and processed data assets. |
| `src/` | Data preparation, model, training, and evaluation code. |
| `notebooks/` | Exploratory, training, and evaluation notebooks. |
| `models/` | Saved model artifacts. |
| `results/` | Existing metric, loss, calibration, and per-ball result files. |
| `report/tables/` | CSV and Markdown report tables. |
| `report/figures/` | PNG and PDF report figures. |

### How to reproduce

Run the notebooks in their repository-numbered workflow order, then generate the report:

- [01_data_study.ipynb](notebooks/01_data_study.ipynb)
- [02_data_preprocess.ipynb](notebooks/02_data_preprocess.ipynb)
- [03_simple_models.ipynb](notebooks/03_simple_models.ipynb)
- [04_simple_neural_models.ipynb](notebooks/04_simple_neural_models.ipynb)
- [05_data_generation_sequential.ipynb](notebooks/05_data_generation_sequential.ipynb)
- [06_baseline.ipynb](notebooks/06_baseline.ipynb)
- [07_lstm_add.ipynb](notebooks/07_lstm_add.ipynb)
- [08_batter_stats.ipynb](notebooks/08_batter_stats.ipynb)
- [09_result_analyze.ipynb](notebooks/09_result_analyze.ipynb)
- [10_logistic_evaluation.ipynb](notebooks/10_logistic_evaluation.ipynb)
- [11_evaluation_metrics.ipynb](notebooks/11_evaluation_metrics.ipynb)
- [12_probability_bins.ipynb](notebooks/12_probability_bins.ipynb)
- `report/make_report.py`

## Full report

See [report/REPORT.md](report/REPORT.md) for the full tables, figures, and fold-level comparisons.
