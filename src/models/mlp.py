import torch
import torch.nn as nn

class MLPModel(nn.Module):
    def __init__(self, input_dim, mid_dim=16, dropout=0):
        super(MLPModel, self).__init__()
        self.fc = nn.Sequential(
            nn.Linear(input_dim, mid_dim // 4),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(mid_dim // 4, mid_dim),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(mid_dim, mid_dim),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(mid_dim, mid_dim // 4),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(mid_dim // 4, 1),
        )

    def compute_loss(self, pred, labels):
        criterion = nn.BCEWithLogitsLoss()
        pred = pred.reshape(-1)
        labels = labels.to(dtype=pred.dtype).reshape(-1)
        if pred.shape != labels.shape:
            raise ValueError(
                f"Prediction shape {tuple(pred.shape)} must match "
                f"label shape {tuple(labels.shape)}"
            )
        return criterion(pred, labels)
    
    def forward(self, x, y=None):
        pred = self.fc(x).squeeze(-1)
        loss = self.compute_loss(pred, y) if y is not None else None
        return pred, loss


class MLPModelBatter(MLPModel):
    def __init__(self, batter_dim, mid_dim, dropout=0.0):
        super().__init__(input_dim=3, mid_dim=mid_dim, dropout=dropout)
        self.batter_enc = torch.nn.Sequential(          # shared weights
            torch.nn.Linear(3, batter_dim), torch.nn.ReLU(),
            torch.nn.Dropout(dropout),
            torch.nn.Linear(batter_dim, batter_dim), torch.nn.ReLU(),
        )
        self.batter_head = torch.nn.Sequential(
            torch.nn.Linear(2 * batter_dim + 3, batter_dim), torch.nn.ReLU(),
            torch.nn.Linear(batter_dim, 1),
        )
        torch.nn.init.zeros_(self.batter_head[-1].weight)
        torch.nn.init.zeros_(self.batter_head[-1].bias)

    def forward(self, x, y):
        state = x[:, :3]
        h_striker = self.batter_enc(x[:, 3:6])
        h_non_striker = self.batter_enc(x[:, 6:9])
        z = torch.cat([h_striker, h_non_striker, state], dim=1)   # order preserved
        batter_pred = self.batter_head(z).squeeze(-1)
        pred = super().forward(state)[0] + batter_pred
        return pred, self.compute_loss(pred, y)