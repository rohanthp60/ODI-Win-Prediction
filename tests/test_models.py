import torch

from src.models.mlp import MLPModel, MLPModelBatter


def test_mlp_forward_accepts_long_labels():
    model = MLPModel(input_dim=3)
    x = torch.randn(4, 3)
    y = torch.tensor([0, 1, 0, 1], dtype=torch.int64)

    pred, loss = model(x, y)

    assert pred.shape == (4,)
    assert loss.ndim == 0
    assert torch.isfinite(loss)


def test_mlp_batter_forward_has_matching_prediction_and_label_shapes():
    model = MLPModelBatter(
        batter1_dim=8,
        batter2_dim=8,
        mid_dim=16,
    )
    x = torch.randn(4, 9)
    y = torch.tensor([0, 1, 0, 1], dtype=torch.int64)

    pred, loss = model(x, y)

    assert pred.shape == (4,)
    assert loss.ndim == 0
    assert torch.isfinite(loss)
