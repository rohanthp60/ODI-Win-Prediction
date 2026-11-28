from typing import Literal

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)


FEATURES = ["runs", "wickets", "balls"]
PHASE_BALLS = [(0, 60), (61, 150), (151, 240), (241, 300)]


def _phase_scores(labels, probabilities, balls, phase=None, threshold=0.5):
    if phase is None:
        indices = np.arange(len(balls))
    else:
        start, end = PHASE_BALLS[phase]
        indices = np.flatnonzero((balls >= start) & (balls <= end))

    phase_labels = labels[indices]
    phase_probabilities = probabilities[indices]
    if len(phase_labels) == 0:
        return {
            "accuracy": None,
            "f1_score": None,
            "precision": None,
            "recall": None,
            "auc": None,
        }

    predictions = (phase_probabilities >= threshold).astype(int)
    auc = (
        float(roc_auc_score(phase_labels, phase_probabilities))
        if np.unique(phase_labels).size == 2
        else None
    )
    return {
        "accuracy": float(accuracy_score(phase_labels, predictions)),
        "f1_score": float(f1_score(phase_labels, predictions, zero_division=0)),
        "precision": float(
            precision_score(phase_labels, predictions, zero_division=0)
        ),
        "recall": float(recall_score(phase_labels, predictions, zero_division=0)),
        "auc": auc,
    }


def _run_by_ball_features(frame, features):
    transformed = frame[features].astype(float).copy()
    transformed.loc[:, "runs"] = (
        transformed["runs"] / transformed["balls"].clip(lower=1)
    )
    transformed.loc[:, "balls"] = transformed["balls"] / 300
    transformed.loc[:, "wickets"] = transformed["wickets"] / 10
    return transformed


def _fold_features(train_frame, test_frame, features):
    return (
        _run_by_ball_features(train_frame, features),
        _run_by_ball_features(test_frame, features),
    )


def _per_ball_summary(balls, sample_losses):
    means = [None] * 301
    std = [None] * 301
    counts = [0] * 301

    for ball in np.unique(balls):
        ball_losses = sample_losses[balls == ball]
        means[int(ball)] = float(np.mean(ball_losses))
        std[int(ball)] = float(np.std(ball_losses))
        counts[int(ball)] = int(len(ball_losses))

    return {"means": means, "std": std, "counts": counts}


def _average_metric(fold_metrics, metric):
    values = [fold[metric] for fold in fold_metrics if fold[metric] is not None]
    return float(np.mean(values)) if values else None


def _to_balls_played(balls, ball_coordinate):
    if ball_coordinate == "balls_played":
        return balls
    return 300 - balls


def evaluate_logistic_regression(
    data,
    test_splits,
    ball_coordinate: Literal["balls_left", "balls_played"],
    features=FEATURES,
    threshold=0.5,
    model_configs=None,
):
    """Evaluate with raw ``balls`` indexed as played in the first or left in the second innings."""
    splits = list(test_splits)
    if not splits:
        raise ValueError("At least one train/test fold is required")
    if ball_coordinate not in ("balls_left", "balls_played"):
        raise ValueError(f"Unknown ball coordinate: {ball_coordinate}")

    model_configs = model_configs or {}
    fold_metrics = []
    per_ball_losses = []
    labels = data["labels"].to_numpy(dtype=int)
    ball_indices = np.rint(data["balls"].to_numpy()).astype(int)
    ball_indices = np.clip(ball_indices, 0, 300)

    for train_indices, test_indices in splits:
        train_frame = data.iloc[train_indices]
        test_frame = data.iloc[test_indices]
        x_train, x_test = _fold_features(train_frame, test_frame, features)
        y_train = labels[train_indices]
        y_test = labels[test_indices]
        if np.unique(y_train).size < 2:
            raise ValueError("Each training fold must contain both outcome classes")

        model = LogisticRegression(**model_configs)
        model.fit(x_train, y_train)
        positive_class = np.flatnonzero(model.classes_ == 1)
        if len(positive_class) != 1:
            raise ValueError("Logistic regression did not fit the positive class")
        probabilities = model.predict_proba(x_test)[:, positive_class[0]]

        sample_losses = -(
            y_test
            * np.log(
                np.clip(
                    probabilities,
                    np.finfo(float).eps,
                    1 - np.finfo(float).eps,
                )
            )
            + (1 - y_test)
            * np.log(
                np.clip(
                    1 - probabilities,
                    np.finfo(float).eps,
                    1 - np.finfo(float).eps,
                )
            )
        )
        fold_balls = ball_indices[test_indices]
        phase_balls = _to_balls_played(fold_balls, ball_coordinate)
        metrics = _phase_scores(
            y_test, probabilities, phase_balls, threshold=threshold
        )
        metrics["log_loss"] = float(
            log_loss(y_test, probabilities, labels=[0, 1])
        )
        metrics["phases"] = [
            _phase_scores(
                y_test, probabilities, phase_balls, phase=phase, threshold=threshold
            )
            for phase in range(len(PHASE_BALLS))
        ]
        fold_metrics.append(metrics)
        per_ball_losses.append(_per_ball_summary(fold_balls, sample_losses))

    fold_losses = [fold["log_loss"] for fold in fold_metrics]
    return {
        "fold_metrics": fold_metrics,
        "average_metrics": {
            metric: _average_metric(fold_metrics, metric)
            for metric in (
                "accuracy",
                "f1_score",
                "precision",
                "recall",
                "auc",
                "log_loss",
            )
        },
        "fold_losses": fold_losses,
        "avg_loss": float(np.mean(fold_losses)),
        "per_ball_losses": per_ball_losses,
    }
