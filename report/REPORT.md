# Cricket Win Prediction — Full Report

## Abstract
This study evaluates whether neural models improve one-day international (ODI) cricket win prediction over logistic regression, and whether batter-level information or sequential match-state data provide additional benefit. Using 2,040 Cricsheet matches, we compare logistic regression, a multilayer perceptron (MLP), an MLP augmented with batter statistics, and a long short-term memory (LSTM) model. First and second innings are modeled separately, with performance assessed using five-fold cross-validation grouped by match.

In the first innings, the MLP achieved a log loss of 0.6025, a small improvement over the best logistic variant (0.6046). In the second innings, the MLP with batter statistics performed best, with a log loss of 0.3659, AUC of 0.9147, and accuracy of 0.8271, modestly improving on the run-by-balls logistic baseline. The LSTM did not outperform the MLP in either innings. Overall, neural models offered limited gains, with results varying by innings and model; the clearest consistent advantage appeared in late first-innings predictions. 


## Setup

The dataset, split, class-count, and configuration details are summarized in the T6 appendix tables.

## Methodology
Cricsheet data consists of ball-by-ball data of every cricket match played. It consists of all international, list-A and club level matches. Here we aim to determin probability of winning the match, given in any match state. We denote any match state of a given match by triples (runs, balls, wickets). Their meaning varies depending on which inning it is:
For the first innings:
 - runs: Runs scored
 - wickets: Wicket lost
 - balls: Legal balls played

For the second:
 - runs: Runs left to chase
 - wickets: Wickets left
 - balls: Legal balls left

We focus on ODI matches among all the types. There were over 3,000 matches data. After excluding:
 - Matches with no result
 - Reduced overs
 - Womens matches
 - Matches involving any other team apart from national teams

We get down to about 2,000 matches.

### Data Preprocessing
The dataset in it's raw form was not suitable. Each had information on deliveries individually:
 - Runs scored off it
 - Extras
 - Wickets

It had no running score board. And the deliveries where grouped by overs.
To get the match-state tripples, we had to iterate through each over, check if it's legal delivery or it's wickets, and we had to update the match states and record them. We had to pay special attention not to split the data to train and test right away, as there was a risk data from single innings could go into train and test set. After collecting each state to it's one match array, we split the data by match instead of the states, then decomposed each match into individual states.



### Model Selection
Intially, Logistic Regression was tried. Then we added complexity introducing a deep neural network. LSTM was also tried, because we thought it would be easier to predict a match from it's given state, if we had information on how we got to that state. And lastly, we tried injecting batters-performance information in each state to make predictions better.

We evaluated the losses of each model config across 5 folds. We selected the best config for each model based on mean loss across 5 folds. Then we compared these models, and found complex models although had positive gains over Logistic, but the gains were too small to be significant.




## Main comparison

The tables report overall metrics and fold-matched paired improvements. Raw-logistic comparisons are included for log loss; the raw variant is not the baseline for AUC or accuracy.

### T1 — First innings

Overall log loss, AUC, and accuracy as mean ± sample SD across folds.

| Model                          | log loss        | AUC             | accuracy        |
|:-------------------------------|:----------------|:----------------|:----------------|
| Logistic (run-by-balls)        | 0.6133 ± 0.0079 | 0.7202 ± 0.0116 | 0.6565 ± 0.0092 |
| MLP                            | **0.6025 ± 0.0084** | **0.7298 ± 0.0127** | **0.6622 ± 0.0112** |
| MLP + batter stats             | 0.6035 ± 0.0085 | 0.7293 ± 0.0142 | 0.6613 ± 0.0126 |
| LSTM                           | 0.6049 ± 0.0074 | 0.7252 ± 0.0142 | 0.6585 ± 0.0125 |
| Logistic (raw) — log loss only | 0.6046 ± 0.0083 |                 |                 |

### T1 — Second innings

Overall log loss, AUC, and accuracy as mean ± sample SD across folds.

| Model                          | log loss        | AUC             | accuracy        |
|:-------------------------------|:----------------|:----------------|:----------------|
| Logistic (run-by-balls)        | 0.3798 ± 0.0333 | 0.9092 ± 0.0163 | 0.8230 ± 0.0206 |
| MLP                            | 0.3708 ± 0.0303 | 0.9128 ± 0.0164 | 0.8225 ± 0.0197 |
| MLP + batter stats             | **0.3659 ± 0.0330** | **0.9147 ± 0.0166** | **0.8271 ± 0.0221** |
| LSTM                           | 0.3730 ± 0.0293 | 0.9101 ± 0.0165 | 0.8220 ± 0.0217 |
| Logistic (raw) — log loss only | 0.3886 ± 0.0309 |                 |                 |

### T2 — First innings

Fold-matched improvement over Logistic (run-by-balls); positive values mean better performance.

| Model              |   log_loss fold 1 |   log_loss fold 2 |   log_loss fold 3 |   log_loss fold 4 |   log_loss fold 5 |   log_loss mean | log_loss folds better   |   AUC fold 1 |   AUC fold 2 |   AUC fold 3 |   AUC fold 4 |   AUC fold 5 |   AUC mean | AUC folds better   |   accuracy fold 1 |   accuracy fold 2 |   accuracy fold 3 |   accuracy fold 4 |   accuracy fold 5 |   accuracy mean | accuracy folds better   |
|:-------------------|------------------:|------------------:|------------------:|------------------:|------------------:|----------------:|:------------------------|-------------:|-------------:|-------------:|-------------:|-------------:|-----------:|:-------------------|------------------:|------------------:|------------------:|------------------:|------------------:|----------------:|:------------------------|
| MLP                |            0.0099 |            0.0114 |            0.0102 |            0.0109 |            0.012  |          0.0109 | 5/5                     |       0.0091 |       0.011  |       0.0077 |       0.0055 |       0.0148 |     0.0096 | 5/5                |            0.0074 |            0.0068 |            0.0019 |            0.0025 |            0.0101 |          0.0057 | 5/5                     |
| MLP + batter stats |            0.0102 |            0.0104 |            0.0084 |            0.0085 |            0.0116 |          0.0098 | 5/5                     |       0.0075 |       0.0112 |       0.0049 |       0.0072 |       0.015  |     0.0092 | 5/5                |            0.0033 |            0.0058 |           -0.0008 |            0.0056 |            0.0101 |          0.0048 | 4/5                     |
| LSTM               |            0.0075 |            0.0051 |            0.0097 |            0.0084 |            0.0117 |          0.0085 | 5/5                     |       0.0041 |       0.0053 |       0.0008 |       0.0037 |       0.0117 |     0.0051 | 5/5                |           -0.0019 |            0.0026 |           -0.0023 |            0.0032 |            0.0085 |          0.002  | 3/5                     |

No p-values are given because folds share training data; uncertainty is across 5 folds only.

### T2 — Second innings

Fold-matched improvement over Logistic (run-by-balls); positive values mean better performance.

| Model              |   log_loss fold 1 |   log_loss fold 2 |   log_loss fold 3 |   log_loss fold 4 |   log_loss fold 5 |   log_loss mean | log_loss folds better   |   AUC fold 1 |   AUC fold 2 |   AUC fold 3 |   AUC fold 4 |   AUC fold 5 |   AUC mean | AUC folds better   |   accuracy fold 1 |   accuracy fold 2 |   accuracy fold 3 |   accuracy fold 4 |   accuracy fold 5 |   accuracy mean | accuracy folds better   |
|:-------------------|------------------:|------------------:|------------------:|------------------:|------------------:|----------------:|:------------------------|-------------:|-------------:|-------------:|-------------:|-------------:|-----------:|:-------------------|------------------:|------------------:|------------------:|------------------:|------------------:|----------------:|:------------------------|
| MLP                |            0.0062 |            0.0188 |            0.0066 |            0.0013 |            0.0124 |          0.0091 | 5/5                     |       0.0034 |       0.004  |       0.003  |       0.0028 |       0.0044 |     0.0035 | 5/5                |            0.0006 |           -0.0023 |            0.0026 |            0.0001 |           -0.0035 |         -0.0005 | 3/5                     |
| MLP + batter stats |            0.0121 |            0.0151 |            0.0138 |            0.0114 |            0.0171 |          0.0139 | 5/5                     |       0.0049 |       0.0053 |       0.0052 |       0.0051 |       0.0066 |     0.0054 | 5/5                |            0.0015 |            0.0021 |            0.0038 |            0.0048 |            0.008  |          0.004  | 5/5                     |
| LSTM               |            0.0032 |            0.0157 |            0.0077 |           -0.0014 |            0.0091 |          0.0068 | 4/5                     |       0.0018 |      -0.0006 |       0.0014 |      -0      |       0.0017 |     0.0008 | 3/5                |           -0.001  |           -0.0068 |            0.0023 |           -0.0023 |            0.0024 |         -0.0011 | 2/5                     |

No p-values are given because folds share training data; uncertainty is across 5 folds only.

### T2b — First innings

Fold-matched log-loss improvement over Logistic (raw).

| Model              |   Fold 1 improvement |   Fold 2 improvement |   Fold 3 improvement |   Fold 4 improvement |   Fold 5 improvement |   Mean improvement | Folds better   |
|:-------------------|---------------------:|---------------------:|---------------------:|---------------------:|---------------------:|-------------------:|:---------------|
| MLP                |               0.0015 |               0.0042 |               0.0021 |               0.0014 |               0.0014 |             0.0021 | 5/5            |
| MLP + batter stats |               0.0018 |               0.0031 |               0.0003 |              -0.001  |               0.0011 |             0.0011 | 4/5            |
| LSTM               |              -0.0009 |              -0.0021 |               0.0017 |              -0.0011 |               0.0012 |            -0.0003 | 2/5            |

Footnote: Raw is the lower-log-loss logistic variant in the first innings; run-by-balls is lower in the second innings. In the second innings, this table is shown for completeness.

### T2b — Second innings

Fold-matched log-loss improvement over Logistic (raw), shown for completeness.

| Model              |   Fold 1 improvement |   Fold 2 improvement |   Fold 3 improvement |   Fold 4 improvement |   Fold 5 improvement |   Mean improvement | Folds better   |
|:-------------------|---------------------:|---------------------:|---------------------:|---------------------:|---------------------:|-------------------:|:---------------|
| MLP                |               0.0139 |               0.0199 |               0.0191 |               0.0153 |               0.021  |             0.0179 | 5/5            |
| MLP + batter stats |               0.0199 |               0.0162 |               0.0264 |               0.0255 |               0.0257 |             0.0227 | 5/5            |
| LSTM               |               0.0109 |               0.0168 |               0.0202 |               0.0126 |               0.0177 |             0.0156 | 5/5            |

Footnote: Raw is the lower-log-loss logistic variant in the first innings; run-by-balls is lower in the second innings. In the second innings, this table is shown for completeness.

### T7 — First innings summary

Summary values copied from the T2 and T2b computations.

| Model              | Compared with           |   Log-loss mean improvement | Log-loss folds better   |   AUC mean improvement | AUC folds better   |   Accuracy mean improvement | Accuracy folds better   |
|:-------------------|:------------------------|----------------------------:|:------------------------|-----------------------:|:-------------------|----------------------------:|:------------------------|
| MLP                | Logistic (run-by-balls) |                      0.0109 | 5/5                     |                 0.0096 | 5/5                |                      0.0057 | 5/5                     |
| MLP                | Logistic (raw)          |                      0.0021 | 5/5                     |                        |                    |                             |                         |
| MLP + batter stats | Logistic (run-by-balls) |                      0.0098 | 5/5                     |                 0.0092 | 5/5                |                      0.0048 | 4/5                     |
| MLP + batter stats | Logistic (raw)          |                      0.0011 | 4/5                     |                        |                    |                             |                         |
| LSTM               | Logistic (run-by-balls) |                      0.0085 | 5/5                     |                 0.0051 | 5/5                |                      0.002  | 3/5                     |
| LSTM               | Logistic (raw)          |                     -0.0003 | 2/5                     |                        |                    |                             |                         |

### T7 — Second innings summary

Summary values copied from the T2 computations.

| Model              | Compared with           |   Log-loss mean improvement | Log-loss folds better   |   AUC mean improvement | AUC folds better   |   Accuracy mean improvement | Accuracy folds better   |
|:-------------------|:------------------------|----------------------------:|:------------------------|-----------------------:|:-------------------|----------------------------:|:------------------------|
| MLP                | Logistic (run-by-balls) |                      0.0091 | 5/5                     |                 0.0035 | 5/5                |                     -0.0005 | 3/5                     |
| MLP + batter stats | Logistic (run-by-balls) |                      0.0139 | 5/5                     |                 0.0054 | 5/5                |                      0.004  | 5/5                     |
| LSTM               | Logistic (run-by-balls) |                      0.0068 | 4/5                     |                 0.0008 | 3/5                |                     -0.0011 | 2/5                     |

### Fold-paired comparison figure

The grouped bars show fold-level log-loss and AUC improvements by neural model, corresponding to the paired comparisons in T2.

![F4 Paired fold differences](figures/F4_paired_fold_differences.png)

## Where the models differ

Fold-level results are not uniformly positive wherever folds-better is below 5/5; the tables retain those comparisons rather than omitting them.

**Comparisons below 5/5:**

- First innings, T2: MLP + batter stats accuracy (4/5)
- First innings, T2: LSTM accuracy (3/5)
- First innings, T2b: MLP + batter stats log loss (4/5)
- First innings, T2b: LSTM log loss (2/5)
- First innings, T4b: MLP phase 1 AUC (4/5)
- First innings, T4b: MLP phase 1 Accuracy (2/5)
- First innings, T4b: MLP phase 2 AUC (3/5)
- First innings, T4b: MLP phase 2 Accuracy (2/5)
- First innings, T4b: MLP phase 3 AUC (4/5)
- First innings, T4b: MLP phase 3 Accuracy (4/5)
- First innings, T4b: MLP + batter stats phase 1 Accuracy (2/5)
- First innings, T4b: MLP + batter stats phase 2 AUC (2/5)
- First innings, T4b: MLP + batter stats phase 2 Accuracy (3/5)
- First innings, T4b: MLP + batter stats phase 3 AUC (4/5)
- First innings, T4b: MLP + batter stats phase 3 Accuracy (3/5)
- First innings, T4b: LSTM phase 1 AUC (2/5)
- First innings, T4b: LSTM phase 1 Accuracy (2/5)
- First innings, T4b: LSTM phase 2 AUC (2/5)
- First innings, T4b: LSTM phase 2 Accuracy (2/5)
- Second innings, T2: MLP accuracy (3/5)
- Second innings, T2: LSTM log_loss (4/5)
- Second innings, T2: LSTM AUC (3/5)
- Second innings, T2: LSTM accuracy (2/5)
- Second innings, T4b: MLP phase 1 Accuracy (3/5)
- Second innings, T4b: MLP phase 2 Accuracy (3/5)
- Second innings, T4b: MLP phase 3 Accuracy (2/5)
- Second innings, T4b: MLP phase 4 Accuracy (4/5)
- Second innings, T4b: MLP + batter stats phase 2 AUC (4/5)
- Second innings, T4b: MLP + batter stats phase 2 Accuracy (4/5)
- Second innings, T4b: MLP + batter stats phase 3 Accuracy (2/5)
- Second innings, T4b: MLP + batter stats phase 4 Accuracy (4/5)
- Second innings, T4b: LSTM phase 1 AUC (0/5)
- Second innings, T4b: LSTM phase 1 Accuracy (2/5)
- Second innings, T4b: LSTM phase 2 AUC (1/5)
- Second innings, T4b: LSTM phase 2 Accuracy (3/5)
- Second innings, T4b: LSTM phase 3 AUC (2/5)
- Second innings, T4b: LSTM phase 3 Accuracy (2/5)
- Second innings, T4b: LSTM phase 4 AUC (4/5)
- Second innings, T4b: LSTM phase 4 Accuracy (3/5)

### F2 Loss by ball

The per-ball curves show the loss trajectories and fold-to-fold spread for each model in the innings-specific ball coordinate.

![F2 Loss by ball](figures/F2_loss_by_ball.png)

### F3 Loss difference by ball

Positive portions indicate lower per-ball loss than Logistic (run-by-balls), while the zero line marks equal loss.

![F3 Loss difference by ball](figures/F3_loss_difference_by_ball.png)

### T4 — First innings

Phase AUC and accuracy as mean ± sample SD across folds.

| Model                   | AUC phase 1     | accuracy phase 1   | AUC phase 2     | accuracy phase 2   | AUC phase 3     | accuracy phase 3   | AUC phase 4     | accuracy phase 4   |
|:------------------------|:----------------|:-------------------|:----------------|:-------------------|:----------------|:-------------------|:----------------|:-------------------|
| Logistic (run-by-balls) | 0.6320 ± 0.0291 | 0.5975 ± 0.0241    | 0.7277 ± 0.0130 | 0.6622 ± 0.0096    | 0.7594 ± 0.0081 | 0.6823 ± 0.0064    | 0.7362 ± 0.0195 | 0.6738 ± 0.0213    |
| MLP                     | 0.6402 ± 0.0276 | 0.5990 ± 0.0214    | 0.7286 ± 0.0121 | 0.6629 ± 0.0117    | 0.7652 ± 0.0104 | 0.6904 ± 0.0084    | 0.7563 ± 0.0189 | 0.6893 ± 0.0240    |
| MLP + batter stats      | 0.6397 ± 0.0309 | 0.5990 ± 0.0240    | 0.7273 ± 0.0153 | 0.6612 ± 0.0159    | 0.7648 ± 0.0113 | 0.6891 ± 0.0094    | 0.7559 ± 0.0181 | 0.6895 ± 0.0210    |
| LSTM                    | 0.6295 ± 0.0349 | 0.5931 ± 0.0285    | 0.7255 ± 0.0152 | 0.6600 ± 0.0139    | 0.7632 ± 0.0090 | 0.6868 ± 0.0073    | 0.7526 ± 0.0186 | 0.6867 ± 0.0231    |

### T4 — Second innings

Phase AUC and accuracy as mean ± sample SD across folds.

| Model                   | AUC phase 1     | accuracy phase 1   | AUC phase 2     | accuracy phase 2   | AUC phase 3     | accuracy phase 3   | AUC phase 4     | accuracy phase 4   |
|:------------------------|:----------------|:-------------------|:----------------|:-------------------|:----------------|:-------------------|:----------------|:-------------------|
| Logistic (run-by-balls) | 0.8465 ± 0.0200 | 0.7602 ± 0.0289    | 0.8972 ± 0.0235 | 0.8083 ± 0.0256    | 0.9432 ± 0.0135 | 0.8663 ± 0.0170    | 0.9639 ± 0.0117 | 0.8910 ± 0.0215    |
| MLP                     | 0.8479 ± 0.0193 | 0.7562 ± 0.0226    | 0.8983 ± 0.0228 | 0.8075 ± 0.0270    | 0.9442 ± 0.0139 | 0.8654 ± 0.0199    | 0.9679 ± 0.0113 | 0.9002 ± 0.0177    |
| MLP + batter stats      | 0.8498 ± 0.0215 | 0.7665 ± 0.0266    | 0.9003 ± 0.0240 | 0.8116 ± 0.0291    | 0.9463 ± 0.0127 | 0.8673 ± 0.0206    | 0.9686 ± 0.0109 | 0.9003 ± 0.0172    |
| LSTM                    | 0.8441 ± 0.0198 | 0.7588 ± 0.0281    | 0.8966 ± 0.0231 | 0.8066 ± 0.0260    | 0.9429 ± 0.0132 | 0.8648 ± 0.0214    | 0.9646 ± 0.0122 | 0.8936 ± 0.0201    |

### T4b — First innings

Fold-matched phase AUC and accuracy improvements over Logistic (run-by-balls).

| Model              |   Phase |   AUC fold 1 |   AUC fold 2 |   AUC fold 3 |   AUC fold 4 |   AUC fold 5 | AUC mean      | AUC folds better   |   Accuracy fold 1 |   Accuracy fold 2 |   Accuracy fold 3 |   Accuracy fold 4 |   Accuracy fold 5 | Accuracy mean   | Accuracy folds better   |
|:-------------------|--------:|-------------:|-------------:|-------------:|-------------:|-------------:|:--------------|:-------------------|------------------:|------------------:|------------------:|------------------:|------------------:|:----------------|:------------------------|
| MLP                |       1 |       0.0118 |       0.0103 |       0.0065 |       0.0123 |      -0      | 0.0082 (n=5)  | 4/5                |            0.0128 |           -0.0022 |           -0.0046 |            0.0077 |           -0.006  | 0.0015 (n=5)    | 2/5                     |
| MLP                |       2 |      -0.0009 |       0.0034 |       0.0001 |      -0.005  |       0.007  | 0.0009 (n=5)  | 3/5                |           -0.0004 |            0.008  |            0.0005 |           -0.0042 |           -0.0002 | 0.0007 (n=5)    | 2/5                     |
| MLP                |       3 |       0.0042 |       0.0089 |       0.0022 |      -0.0001 |       0.0135 | 0.0058 (n=5)  | 4/5                |            0.0104 |            0.0112 |            0.0015 |           -0.0037 |            0.0212 | 0.0081 (n=5)    | 4/5                     |
| MLP                |       4 |       0.0128 |       0.0214 |       0.016  |       0.0151 |       0.0352 | 0.0201 (n=5)  | 5/5                |            0.0093 |            0.0084 |            0.0124 |            0.0183 |            0.0292 | 0.0155 (n=5)    | 5/5                     |
| MLP + batter stats |       1 |       0.0107 |       0.0131 |       0.0006 |       0.0125 |       0.0018 | 0.0077 (n=5)  | 5/5                |            0.0059 |           -0.001  |           -0.006  |            0.0118 |           -0.0033 | 0.0015 (n=5)    | 2/5                     |
| MLP + batter stats |       2 |      -0.0073 |       0.0034 |      -0.0056 |      -0.0013 |       0.0088 | -0.0004 (n=5) | 2/5                |           -0.0078 |            0.0097 |           -0.0084 |            0.0004 |            0.0011 | -0.0010 (n=5)   | 3/5                     |
| MLP + batter stats |       3 |       0.0035 |       0.0089 |      -0.0001 |       0.0023 |       0.0124 | 0.0054 (n=5)  | 4/5                |            0.0111 |            0.0061 |           -0.0019 |           -0.0002 |            0.0188 | 0.0068 (n=5)    | 3/5                     |
| MLP + batter stats |       4 |       0.0122 |       0.0217 |       0.0167 |       0.0143 |       0.0337 | 0.0197 (n=5)  | 5/5                |            0.0062 |            0.0068 |            0.0206 |            0.0174 |            0.0275 | 0.0157 (n=5)    | 5/5                     |
| LSTM               |       1 |      -0.0045 |      -0.0014 |      -0.0132 |       0.0031 |       0.0035 | -0.0025 (n=5) | 2/5                |           -0.0086 |           -0.0035 |           -0.0117 |            0.0009 |            0.001  | -0.0044 (n=5)   | 2/5                     |
| LSTM               |       2 |      -0.0045 |       0.0028 |      -0.0087 |      -0.0056 |       0.0052 | -0.0021 (n=5) | 2/5                |           -0.0064 |            0.0053 |           -0.0084 |           -0.0035 |            0.0019 | -0.0022 (n=5)   | 2/5                     |
| LSTM               |       3 |       0.0028 |       0.0057 |       0.002  |       0.0006 |       0.0078 | 0.0038 (n=5)  | 5/5                |            0.0059 |            0.0017 |            0.0022 |            0.0012 |            0.0115 | 0.0045 (n=5)    | 5/5                     |
| LSTM               |       4 |       0.0111 |       0.0146 |       0.015  |       0.0131 |       0.0283 | 0.0164 (n=5)  | 5/5                |            0.0007 |            0.0067 |            0.0118 |            0.021  |            0.0242 | 0.0129 (n=5)    | 5/5                     |

Footnote: raw logistic is not available here because metrics/ holds only the run-by-balls variant.

### T4b — Second innings

Fold-matched phase AUC and accuracy improvements over Logistic (run-by-balls).

| Model              |   Phase |   AUC fold 1 |   AUC fold 2 |   AUC fold 3 |   AUC fold 4 |   AUC fold 5 | AUC mean      | AUC folds better   |   Accuracy fold 1 |   Accuracy fold 2 |   Accuracy fold 3 |   Accuracy fold 4 |   Accuracy fold 5 | Accuracy mean   | Accuracy folds better   |
|:-------------------|--------:|-------------:|-------------:|-------------:|-------------:|-------------:|:--------------|:-------------------|------------------:|------------------:|------------------:|------------------:|------------------:|:----------------|:------------------------|
| MLP                |       1 |       0.0007 |       0.0019 |       0.0025 |       0.0008 |       0.0013 | 0.0014 (n=5)  | 5/5                |           -0.0074 |            0.0024 |            0.0038 |            0.001  |           -0.0195 | -0.0040 (n=5)   | 3/5                     |
| MLP                |       2 |       0.0003 |       0.0006 |       0.0031 |       0.0001 |       0.0014 | 0.0011 (n=5)  | 5/5                |            0.0047 |           -0.0109 |            0.0059 |           -0.0083 |            0.0046 | -0.0008 (n=5)   | 3/5                     |
| MLP                |       3 |       0.001  |       0.0011 |       0.0002 |       0.0014 |       0.0014 | 0.0010 (n=5)  | 5/5                |           -0.0047 |           -0.0045 |            0.0014 |            0.0069 |           -0.0036 | -0.0009 (n=5)   | 2/5                     |
| MLP                |       4 |       0.0026 |       0.006  |       0.003  |       0.0041 |       0.0042 | 0.0040 (n=5)  | 5/5                |            0.0197 |            0.0197 |           -0.0064 |            0.0065 |            0.0068 | 0.0092 (n=5)    | 4/5                     |
| MLP + batter stats |       1 |       0.0048 |       0.0006 |       0.0024 |       0.0044 |       0.0047 | 0.0034 (n=5)  | 5/5                |            0.0018 |            0.0086 |            0.0104 |            0.001  |            0.0099 | 0.0063 (n=5)    | 5/5                     |
| MLP + batter stats |       2 |      -0      |       0.0017 |       0.0045 |       0.0045 |       0.0047 | 0.0031 (n=5)  | 4/5                |            0.0012 |           -0.0049 |            0.0041 |            0.0046 |            0.0115 | 0.0033 (n=5)    | 4/5                     |
| MLP + batter stats |       3 |       0.0033 |       0.0035 |       0.0042 |       0.0026 |       0.0017 | 0.0030 (n=5)  | 5/5                |           -0.0039 |           -0.0007 |            0      |            0.0084 |            0.0011 | 0.0010 (n=5)    | 2/5                     |
| MLP + batter stats |       4 |       0.0024 |       0.0073 |       0.0047 |       0.0038 |       0.0051 | 0.0047 (n=5)  | 5/5                |            0.0161 |            0.0167 |           -0.0009 |            0.0039 |            0.0108 | 0.0093 (n=5)    | 4/5                     |
| LSTM               |       1 |      -0.002  |      -0.0034 |      -0.0012 |      -0.0033 |      -0.002  | -0.0024 (n=5) | 0/5                |           -0.0036 |           -0.004  |            0.0021 |           -0.0015 |            0.0003 | -0.0013 (n=5)   | 2/5                     |
| LSTM               |       2 |      -0.0009 |      -0.0018 |       0.0013 |      -0.0009 |      -0.0005 | -0.0006 (n=5) | 1/5                |            0.0002 |           -0.0088 |            0.0039 |           -0.008  |            0.0039 | -0.0017 (n=5)   | 3/5                     |
| LSTM               |       3 |       0.0003 |      -0.0007 |      -0.0002 |      -0.0015 |       0.0004 | -0.0003 (n=5) | 2/5                |           -0.0034 |           -0.0092 |           -0.0006 |            0.0027 |            0.0033 | -0.0015 (n=5)   | 2/5                     |
| LSTM               |       4 |       0.0012 |      -0.0006 |       0.001  |       0.001  |       0.0012 | 0.0007 (n=5)  | 4/5                |            0.0076 |           -0.0007 |            0.006  |            0.0004 |           -0.0003 | 0.0026 (n=5)    | 3/5                     |

Footnote: raw logistic is not available here because metrics/ holds only the run-by-balls variant.

The phase AUC bars summarize T4: the highest first-innings mean is in phase 3, while the highest second-innings mean is in phase 4.

![F5 Phase AUC](figures/F5_phase_auc.png)

## Calibration

T5 reports fold and pooled expected calibration error; the reliability diagram compares observed and predicted probabilities by bin.

### T5 — First innings

Per-fold ECE, mean ± sample SD, and pooled ECE.

| Model                   |   Fold 1 ECE |   Fold 2 ECE |   Fold 3 ECE |   Fold 4 ECE |   Fold 5 ECE | Mean ECE ± SD   |   Pooled ECE |
|:------------------------|-------------:|-------------:|-------------:|-------------:|-------------:|:----------------|-------------:|
| Logistic (run-by-balls) |       0.014  |       0.0292 |       0.0222 |       0.0166 |       0.024  | 0.0212 ± 0.0060 |       0.0131 |
| MLP                     |       0.0232 |       0.0265 |       0.0171 |       0.0238 |       0.0348 | 0.0251 ± 0.0064 |       0.011  |
| MLP + batter stats      |       0.0149 |       0.0368 |       0.0313 |       0.0148 |       0.0299 | 0.0256 ± 0.0101 |       0.0098 |
| LSTM                    |       0.0618 |       0.0461 |       0.0598 |       0.0263 |       0.0115 | 0.0411 ± 0.0218 |       0.0062 |

### T5 — Second innings

Per-fold ECE, mean ± sample SD, and pooled ECE.

| Model                   |   Fold 1 ECE |   Fold 2 ECE |   Fold 3 ECE |   Fold 4 ECE |   Fold 5 ECE | Mean ECE ± SD   |   Pooled ECE |
|:------------------------|-------------:|-------------:|-------------:|-------------:|-------------:|:----------------|-------------:|
| Logistic (run-by-balls) |       0.0168 |       0.0332 |       0.019  |       0.0172 |       0.0261 | 0.0224 ± 0.0071 |       0.0061 |
| MLP                     |       0.0163 |       0.0306 |       0.0146 |       0.0201 |       0.0301 | 0.0223 ± 0.0076 |       0.0053 |
| MLP + batter stats      |       0.0245 |       0.0238 |       0.0256 |       0.0135 |       0.0168 | 0.0208 ± 0.0054 |       0.0082 |
| LSTM                    |       0.0456 |       0.0235 |       0.0194 |       0.0172 |       0.0295 | 0.0270 ± 0.0114 |       0.0091 |

The reliability diagram visualizes the probability-bin calibration summaries reported in T5.

![F1 Reliability diagram](figures/F1_reliability_diagram.png)

## Limitations

- The comparisons use 5 folds and report no significance tests; folds share training data.

- Neural configurations were selected using the same held-out folds whose results are reported.

- Classification metrics, calibration, and per-ball results come from separate runs on identical folds.

## Appendix

### T3 — First innings

Per-fold log loss and classification metrics.

| Model                   |   Fold |   log loss |   accuracy |     F1 |   precision |   recall |    AUC |
|:------------------------|-------:|-----------:|-----------:|-------:|------------:|---------:|-------:|
| Logistic (run-by-balls) |      1 |     0.6138 |     0.6561 | 0.6422 |      0.638  |   0.6465 | 0.7187 |
| Logistic (run-by-balls) |      2 |     0.6084 |     0.6613 | 0.6555 |      0.6347 |   0.6777 | 0.7262 |
| Logistic (run-by-balls) |      3 |     0.6265 |     0.6408 | 0.6387 |      0.644  |   0.6335 | 0.7008 |
| Logistic (run-by-balls) |      4 |     0.6061 |     0.664  | 0.6617 |      0.6638 |   0.6596 | 0.7301 |
| Logistic (run-by-balls) |      5 |     0.6119 |     0.6601 | 0.6668 |      0.6704 |   0.6632 | 0.7249 |
| MLP                     |      1 |     0.6039 |     0.6634 | 0.648  |      0.6471 |   0.6489 | 0.7277 |
| MLP                     |      2 |     0.597  |     0.6682 | 0.6619 |      0.6419 |   0.6833 | 0.7372 |
| MLP                     |      3 |     0.6163 |     0.6426 | 0.6377 |      0.6482 |   0.6276 | 0.7085 |
| MLP                     |      4 |     0.5952 |     0.6665 | 0.6666 |      0.6639 |   0.6694 | 0.7356 |
| MLP                     |      5 |     0.5999 |     0.6703 | 0.6716 |      0.6861 |   0.6577 | 0.7398 |
| MLP + batter stats      |      1 |     0.6036 |     0.6594 | 0.6526 |      0.636  |   0.67   | 0.7261 |
| MLP + batter stats      |      2 |     0.5981 |     0.6671 | 0.6636 |      0.6388 |   0.6904 | 0.7374 |
| MLP + batter stats      |      3 |     0.6181 |     0.64   | 0.6294 |      0.6502 |   0.6099 | 0.7057 |
| MLP + batter stats      |      4 |     0.5977 |     0.6697 | 0.668  |      0.6689 |   0.6672 | 0.7373 |
| MLP + batter stats      |      5 |     0.6003 |     0.6702 | 0.6791 |      0.6776 |   0.6806 | 0.74   |
| LSTM                    |      1 |     0.6063 |     0.6542 | 0.644  |      0.6332 |   0.6551 | 0.7227 |
| LSTM                    |      2 |     0.6033 |     0.6639 | 0.6547 |      0.6399 |   0.6703 | 0.7315 |
| LSTM                    |      3 |     0.6167 |     0.6385 | 0.6493 |      0.6319 |   0.6676 | 0.7016 |
| LSTM                    |      4 |     0.5978 |     0.6672 | 0.6595 |      0.6726 |   0.6469 | 0.7338 |
| LSTM                    |      5 |     0.6002 |     0.6687 | 0.6842 |      0.6691 |   0.6999 | 0.7366 |

### T3 — Second innings

Per-fold log loss and classification metrics.

| Model                   |   Fold |   log loss |   accuracy |     F1 |   precision |   recall |    AUC |
|:------------------------|-------:|-----------:|-----------:|-------:|------------:|---------:|-------:|
| Logistic (run-by-balls) |      1 |     0.3816 |     0.8282 | 0.8227 |      0.8127 |   0.8329 | 0.9083 |
| Logistic (run-by-balls) |      2 |     0.4148 |     0.8049 | 0.8012 |      0.7771 |   0.8269 | 0.895  |
| Logistic (run-by-balls) |      3 |     0.41   |     0.798  | 0.7945 |      0.811  |   0.7788 | 0.8914 |
| Logistic (run-by-balls) |      4 |     0.3415 |     0.8419 | 0.8413 |      0.8481 |   0.8346 | 0.9271 |
| Logistic (run-by-balls) |      5 |     0.3511 |     0.8421 | 0.8463 |      0.8607 |   0.8324 | 0.9244 |
| MLP                     |      1 |     0.3753 |     0.8289 | 0.8225 |      0.8163 |   0.8288 | 0.9117 |
| MLP                     |      2 |     0.396  |     0.8026 | 0.8017 |      0.7674 |   0.8392 | 0.8991 |
| MLP                     |      3 |     0.4034 |     0.8007 | 0.7989 |      0.8084 |   0.7897 | 0.8944 |
| MLP                     |      4 |     0.3403 |     0.842  | 0.8447 |      0.8337 |   0.856  | 0.93   |
| MLP                     |      5 |     0.3388 |     0.8386 | 0.8401 |      0.8706 |   0.8116 | 0.9288 |
| MLP + batter stats      |      1 |     0.3694 |     0.8297 | 0.8244 |      0.8133 |   0.8358 | 0.9132 |
| MLP + batter stats      |      2 |     0.3997 |     0.807  | 0.804  |      0.7775 |   0.8323 | 0.9003 |
| MLP + batter stats      |      3 |     0.3962 |     0.8018 | 0.7995 |      0.8114 |   0.7881 | 0.8967 |
| MLP + batter stats      |      4 |     0.3301 |     0.8467 | 0.8467 |      0.8499 |   0.8436 | 0.9322 |
| MLP + batter stats      |      5 |     0.3341 |     0.85   | 0.857  |      0.854  |   0.86   | 0.9309 |
| LSTM                    |      1 |     0.3784 |     0.8273 | 0.8248 |      0.8012 |   0.8497 | 0.91   |
| LSTM                    |      2 |     0.3991 |     0.7981 | 0.7994 |      0.7575 |   0.8462 | 0.8945 |
| LSTM                    |      3 |     0.4023 |     0.8004 | 0.7987 |      0.8079 |   0.7897 | 0.8928 |
| LSTM                    |      4 |     0.3429 |     0.8396 | 0.842  |      0.8327 |   0.8516 | 0.9271 |
| LSTM                    |      5 |     0.3421 |     0.8444 | 0.8544 |      0.8361 |   0.8735 | 0.926  |

### T6 (a) Setup summary

Match counts, held-out counts, rows, and class totals.

| Matches       | Held out              | Innings        | Rows per fold                      |   Rows total | Class counts                         |
|:--------------|:----------------------|:---------------|:-----------------------------------|-------------:|:-------------------------------------|
| 2,040 matches | 408 held out per fold | First innings  | 121081/120507/120982/121268/120629 |       604467 | class 1=297998.00, class 0=306469.00 |
| 2,040 matches | 408 held out per fold | Second innings | 106345/105006/106678/104436/104365 |       526830 | class 1=261252.00, class 0=265578.00 |

### T6 (b) Fixed configurations

Fixed configurations and epochs per model and innings.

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

### T6 (c) Notebook configurations

Notebook-specific configurations used for metrics and probability bins.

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

The training-curve panels show mean train and test losses across epochs for each fixed neural configuration.

![F6 Training curves](figures/F6_training_curves.png)
