from typing import Literal

import numpy as np
import torch
import torch.nn.functional as F
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import KFold
from torch.utils.data import DataLoader

from src.train import train_model


PHASE_BALLS = [(0, 60), (61, 150), (151, 240), (241, 300)]


def get_phase_scores(labels, probs, balls, phase=None, threshold=0.5):
    if phase is None:
        phase_indices = np.arange(len(balls))
    else:
        start, end = PHASE_BALLS[phase]
        phase_indices = np.flatnonzero((balls >= start) & (balls <= end))

    phase_labels = labels[phase_indices]
    phase_probs = probs[phase_indices]
    phase_preds = (phase_probs >= threshold).astype(int)

    return {
        "accuracy": accuracy_score(phase_labels, phase_preds),
        "f1_score": f1_score(phase_labels, phase_preds, zero_division=0),
        "precision": precision_score(
            phase_labels, phase_preds, zero_division=0
        ),
        "recall": recall_score(phase_labels, phase_preds, zero_division=0),
        "auc": (
            roc_auc_score(phase_labels, phase_probs)
            if np.unique(phase_labels).size == 2
            else None
        ),
    }


def _iter_trained_folds(
    model_constructor,
    model_configs,
    data,
    dataset_constructor,
    device="cuda",
    test_splits=None,
    collate_fn=None,
    dataset_config=None,
    batch_size=1024,
    epochs=10,
):
    if test_splits is None:
        test_splits = KFold(
            n_splits=5, shuffle=True, random_state=42
        ).split(data)
    dataset_config = dataset_config or {}

    for train_indices, test_indices in test_splits:
        train_data = dataset_constructor(
            [data[index] for index in train_indices], **dataset_config
        )
        test_data = dataset_constructor(
            [data[index] for index in test_indices], **dataset_config
        )
        loader_config = {
            "batch_size": batch_size,
            "shuffle": True,
            "collate_fn": collate_fn,
        }
        train_loader = DataLoader(train_data, **loader_config)
        test_loader = DataLoader(test_data, **loader_config)

        model = model_constructor(**model_configs)
        optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
        model, _, _ = train_model(
            model, train_loader, test_loader, optimizer, epochs, device
        )
        yield model, test_loader


def _get_batch_logits_labels_balls(
    model, batch, device, sequential, ball_coordinate="balls_left"
):
    if ball_coordinate not in {"balls_left", "balls_played"}:
        raise ValueError(f"Unknown ball coordinate: {ball_coordinate}")

    if sequential:
        batch = {key: value.to(device) for key, value in batch.items()}
        logits, _ = model(**batch)
        valid_mask = batch["loss_mask"].bool()
        ball_values = batch["innings"][..., 2][valid_mask] * 300
        if ball_coordinate == "balls_left":
            ball_values = 300 - ball_values
        return (
            logits[valid_mask],
            batch["labels"][valid_mask],
            ball_values,
        )

    x = batch["x"].to(device)
    labels = batch["y"].to(device)
    logits, _ = model(x, labels)
    ball_values = x[:, 2] * 300
    if ball_coordinate == "balls_left":
        ball_values = 300 - ball_values
    return logits, labels, ball_values


def evaluate_metrics(
    model_constructor,
    model_configs,
    data,
    dataset_constructor,
    device="cuda",
    test_splits=None,
    threshold=0.5,
    collate_fn=None,
    dataset_config=None,
    batch_size=1024,
    epochs=10,
    ball_coordinate: Literal["balls_left", "balls_played"] = "balls_left",
):
    metrics = []
    sequential = collate_fn is not None

    for model, test_loader in _iter_trained_folds(
        model_constructor,
        model_configs,
        data,
        dataset_constructor,
        device,
        test_splits,
        collate_fn,
        dataset_config,
        batch_size,
        epochs,
    ):
        probs = []
        labels = []
        balls = []
        model.eval()
        model = model.to(device)

        with torch.no_grad():
            for batch in test_loader:
                logits, batch_labels, batch_balls = (
                    _get_batch_logits_labels_balls(
                        model, batch, device, sequential, ball_coordinate
                    )
                )
                probs.append(torch.sigmoid(logits).cpu())
                labels.append(batch_labels.cpu())
                balls.append(batch_balls.cpu())

        labels = torch.cat(labels).numpy()
        probs = torch.cat(probs).numpy()
        balls = torch.cat(balls).numpy()
        fold_metrics = get_phase_scores(
            labels, probs, balls, threshold=threshold
        )
        fold_metrics["phases"] = [
            get_phase_scores(
                labels, probs, balls, phase=phase, threshold=threshold
            )
            for phase in range(len(PHASE_BALLS))
        ]
        metrics.append(fold_metrics)

    return metrics


def evaluate_per_ball_losses(
    model_constructor,
    model_configs,
    data,
    dataset_constructor,
    device="cuda",
    test_splits=None,
    collate_fn=None,
    dataset_config=None,
    batch_size=1024,
    epochs=10,
):
    fold_results = []
    sequential = collate_fn is not None

    for model, test_loader in _iter_trained_folds(
        model_constructor,
        model_configs,
        data,
        dataset_constructor,
        device,
        test_splits,
        collate_fn,
        dataset_config,
        batch_size,
        epochs,
    ):
        loss_sums = torch.zeros(301, dtype=torch.float64, device=device)
        squared_loss_sums = torch.zeros_like(loss_sums)
        counts = torch.zeros(301, dtype=torch.int64, device=device)
        model.eval()
        model = model.to(device)

        with torch.no_grad():
            for batch in test_loader:
                logits, labels, balls = _get_batch_logits_labels_balls(
                    model, batch, device, sequential
                )
                losses = F.binary_cross_entropy_with_logits(
                    logits,
                    labels.to(dtype=logits.dtype),
                    reduction="none",
                )
                ball_indices = torch.round(balls).long().clamp(0, 300)
                loss_sums.scatter_add_(
                    0, ball_indices, losses.to(torch.float64)
                )
                squared_loss_sums.scatter_add_(
                    0, ball_indices, losses.to(torch.float64).square()
                )
                counts.scatter_add_(
                    0, ball_indices, torch.ones_like(ball_indices)
                )

        means = torch.full((301,), float("nan"), dtype=torch.float64, device=device)
        std = torch.full_like(means, float("nan"))
        has_values = counts > 0
        means[has_values] = loss_sums[has_values] / counts[has_values]
        variance = (
            squared_loss_sums[has_values] / counts[has_values]
            - means[has_values].square()
        ).clamp_min(0)
        std[has_values] = variance.sqrt()
        fold_results.append(
            {
                "means": means.cpu().tolist(),
                "std": std.cpu().tolist(),
            }
        )

    return fold_results


evaluate_loss = evaluate_per_ball_losses
