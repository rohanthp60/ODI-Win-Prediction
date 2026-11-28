import numpy as np
import pandas as pd

from src.logistic_evaluation import _to_balls_played, evaluate_logistic_regression


def test_logistic_evaluation_reports_fold_metrics_and_balls_left_losses():
    data = pd.DataFrame(
        {
            "runs": [0, 3, 5, 7, 1, 4, 6, 8],
            "wickets": [0, 1, 2, 3, 0, 1, 2, 3],
            "balls": [300, 240, 150, 30, 299, 239, 149, 29],
            "labels": [0, 0, 1, 1, 0, 0, 1, 1],
        }
    )
    train_indices = np.array([0, 1, 2, 3])
    test_indices = np.array([4, 5, 6, 7])

    results = evaluate_logistic_regression(
        data,
        [(train_indices, test_indices)],
        ball_coordinate="balls_left",
    )

    assert len(results["fold_metrics"]) == 1
    assert len(results["per_ball_losses"]) == 1
    assert np.isfinite(results["fold_metrics"][0]["log_loss"])
    ball_losses = results["per_ball_losses"][0]
    assert len(ball_losses["means"]) == 301
    assert ball_losses["counts"][299] == 1
    assert ball_losses["counts"][239] == 1
    assert ball_losses["counts"][149] == 1
    assert ball_losses["counts"][29] == 1


def test_logistic_evaluation_indexes_first_innings_by_balls_played():
    data = pd.DataFrame(
        {
            "runs": [0, 3, 5, 7, 1, 4, 6, 8],
            "wickets": [0, 1, 2, 3, 0, 1, 2, 3],
            "balls": [0, 60, 150, 270, 1, 61, 151, 271],
            "labels": [0, 0, 1, 1, 0, 0, 1, 1],
        }
    )
    train_indices = np.array([0, 1, 2, 3])
    test_indices = np.array([4, 5, 6, 7])

    results = evaluate_logistic_regression(
        data,
        [(train_indices, test_indices)],
        ball_coordinate="balls_played",
    )

    ball_losses = results["per_ball_losses"][0]
    assert ball_losses["counts"][1] == 1
    assert ball_losses["counts"][61] == 1
    assert ball_losses["counts"][151] == 1
    assert ball_losses["counts"][271] == 1


def test_logistic_phase_coordinate_conversion():
    balls_played = np.array([0, 60, 150, 270])
    balls_left = 300 - balls_played

    np.testing.assert_array_equal(
        _to_balls_played(balls_played, "balls_played"), balls_played
    )
    np.testing.assert_array_equal(
        _to_balls_played(balls_left, "balls_left"), balls_played
    )
