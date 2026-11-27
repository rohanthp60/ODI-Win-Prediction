import torch
import torch.nn as nn

from .mlp import MLPModel

def collate_fn(batch):
    max_len = max(len(b['innings']) for b in batch)
    dim = batch[0]['innings'].shape[-1]
    batch_innings = torch.stack([
        torch.concat((b['innings'], 
        torch.ones(max_len - len(b['innings']), dim).float()))
        for b in batch]).float()
    batch_loss_mask = torch.stack([
        torch.concat((
            torch.ones(len(b["innings"])),
            torch.zeros(max_len - len(b["innings"]))
        ))
        for b in batch
    ]).float()
    batch_labels = torch.tensor([b['labels'] for b in batch], dtype=torch.float32).unsqueeze(1).repeat(1, max_len)

    return {
        'innings': batch_innings,
        'loss_mask': batch_loss_mask,
        'labels': batch_labels
    }

class LSTMBaseLine(MLPModel):
    def __init__(self, input_dim=8, hidden_dim=16, mid_dim=64, dropout=0):
        super().__init__(input_dim=hidden_dim, mid_dim=mid_dim, dropout=dropout)
        self.projector = nn.Linear(3, input_dim)
        self.lstm = nn.LSTM(input_size=input_dim, hidden_size=hidden_dim, batch_first=True, dropout=dropout)
    
    def compute_loss(self, logits, loss_mask, labels):
        loss_fn = nn.BCEWithLogitsLoss(reduction='none')
        loss = loss_fn(logits, labels)
        loss = loss * loss_mask
        return loss.sum() / loss_mask.sum()

    def forward(self, innings, loss_mask, labels):
        projected_innings = self.projector(innings)
        lstm_out, _ = self.lstm(projected_innings)
        logits = self.fc(lstm_out)
        logits = logits.squeeze(-1)
        loss = self.compute_loss(logits, loss_mask, labels)
        return logits, loss
