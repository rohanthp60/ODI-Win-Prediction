import numpy as np
import torch
from torch import nn

import src.evaluation as evaluation
import src.logistic_evaluation as logistic_evaluation
from src.data.dataset import WinPredictionDatasetMLP


class FixedLogitModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.scale = nn.Parameter(torch.tensor(1.0))

    def forward(self, x, y):
        logits = self.scale * x[:, 0]
        loss = nn.functional.binary_cross_entropy_with_logits(
            logits, y.to(dtype=logits.dtype)
        )
        return logits, loss


def _small_fold_data():
    balls_left_by_phase = [270, 200, 100, 30]
    data = []
    for _ in range(2):
        for balls_left in balls_left_by_phase:
            for label in (0, 1):
                data.append(
                    {
                        "runs": label * 20,
                        "wickets": 2,
                        "balls": balls_left,
                        "labels": label,
                    }
                )
    return data


def _skip_training(model, *_args, **_kwargs):
    return model, [], []


def test_get_phase_scores_and_loss_alias():
    labels = np.array([0, 1, 0, 1])
    probs = np.array([0.1, 0.9, 0.2, 0.8])
    balls = np.array([30, 30, 100, 100])

    scores = evaluation.get_phase_scores(labels, probs, balls, phase=0)

    assert scores == {
        "accuracy": 1.0,
        "f1_score": 1.0,
        "precision": 1.0,
        "recall": 1.0,
        "auc": 1.0,
    }
    assert evaluation.evaluate_loss is evaluation.evaluate_per_ball_losses


def test_phases_include_exact_configured_ball_boundaries():
    expected_phases = [(0, 60), (61, 150), (151, 240), (241, 300)]
    boundary_balls = np.array([0, 60, 61, 150, 151, 240, 241, 300])
    labels = np.tile([0, 1], 4)
    probs = np.where(labels == 1, 0.9, 0.1)

    assert evaluation.PHASE_BALLS == expected_phases
    assert logistic_evaluation.PHASE_BALLS == expected_phases
    for phase in range(len(expected_phases)):
        scores = evaluation.get_phase_scores(
            labels, probs, boundary_balls, phase=phase
        )
        assert scores["accuracy"] == 1.0
        assert scores["auc"] == 1.0


def test_batch_ball_coordinates_are_converted_to_balls_played():
    data = [
        {"runs": 0, "wickets": 1, "balls": 30, "labels": 0},
        {"runs": 10, "wickets": 2, "balls": 270, "labels": 1},
    ]
    batch = next(
        iter(
            torch.utils.data.DataLoader(
                WinPredictionDatasetMLP(data), batch_size=2
            )
        )
    )
    model = FixedLogitModel()

    _, _, balls_played = evaluation._get_batch_logits_labels_balls(
        model, batch, "cpu", sequential=False, ball_coordinate="balls_played"
    )
    _, _, converted_balls_left = evaluation._get_batch_logits_labels_balls(
        model, batch, "cpu", sequential=False, ball_coordinate="balls_left"
    )

    np.testing.assert_allclose(balls_played.numpy(), [30, 270])
    np.testing.assert_allclose(converted_balls_left.numpy(), [270, 30])


def test_fold_metrics_and_per_ball_losses(monkeypatch):
    monkeypatch.setattr(evaluation, "train_model", _skip_training)
    data = _small_fold_data()
    split = [(np.arange(8, 16), np.arange(8))]
    options = {
        "model_constructor": FixedLogitModel,
        "model_configs": {},
        "data": data,
        "dataset_constructor": WinPredictionDatasetMLP,
        "device": "cpu",
        "test_splits": split,
        "batch_size": 4,
    }

    metrics = evaluation.evaluate_metrics(**options)
    assert len(metrics) == 1
    assert set(metrics[0]) == {
        "accuracy",
        "f1_score",
        "precision",
        "recall",
        "auc",
        "phases",
    }
    assert len(metrics[0]["phases"]) == 4
    assert all(phase["auc"] == 1.0 for phase in metrics[0]["phases"])

    losses = evaluation.evaluate_per_ball_losses(**options)
    assert len(losses) == 1
    assert len(losses[0]["means"]) == len(losses[0]["std"]) == 301
    assert all(np.isfinite(losses[0]["means"][ball]) for ball in (30, 100, 200, 270))
    assert np.isnan(losses[0]["means"][0])
