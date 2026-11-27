from torch.utils.data import Dataset
import torch

class WinPredictionDatasetMLP(Dataset):
    def __init__(self, data, rescale=False):
            self.data = data
            self.rescale_values = {
                "runs": 300,
                "wickets": 10,
                "balls": 300
            }
            self.rescale = rescale
    
    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        # input_features = torch.tensor([data_item[k] / (self.rescale_values[k] if self.rescale else 1)
        #                                for k in ["runs", "wickets", "balls"]], dtype=torch.float32)
        input_features = torch.tensor([
            self.data[idx]["runs"] / max(self.data[idx]["balls"], 1),
            self.data[idx]["wickets"] / 10,
            self.data[idx]["balls"] / 300
        ], dtype=torch.float32)
        labels = torch.tensor(self.data[idx]["labels"])
        return { "x": input_features, "y": labels }

class WinPredictionDatasetLSTM(Dataset):
    def __init__(self, data, keys, rescale=False):
        self.keys = keys
        self.data = [{'innings': torch.tensor(d['innings']).float(), 
                      'labels': torch.tensor(d['labels'], dtype=torch.float32)}
                      for d in data]
        self.rescale_values = {
                    "runs": 300,
                    "wickets": 10,
                    "balls": 300
                }
        self.rescale_tensor = torch.tensor([self.rescale_values[k] for k in keys]).float()
        self.rescale = rescale

    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        innings_data = self.data[idx]['innings'].clone()
        if self.rescale:
            feature_indices = {key: index for index, key in enumerate(self.keys)}
            runs_index = feature_indices.get("runs")
            wickets_index = feature_indices.get("wickets")
            balls_index = feature_indices.get("balls")

            if wickets_index is not None:
                innings_data[:, wickets_index] = innings_data[:, wickets_index] / 10
            if runs_index is not None and balls_index is not None:
                innings_data[:, runs_index] = innings_data[:, runs_index] / torch.clamp(
                    self.data[idx]['innings'][:, balls_index], min=1
                )
            if balls_index is not None:
                innings_data[:, balls_index] = innings_data[:, balls_index] / 300
        return {'innings': innings_data,
                'labels': self.data[idx]['labels']}

class WinPredictionDatasetBatters(WinPredictionDatasetMLP):
    def __init__(self, data, rescale=False):
        super().__init__(data)
        self.data = data
        self.rescale = rescale

    def __getitem__(self, idx):
        data_item = self.data[idx]
        match_state_features = torch.tensor([
            data_item["runs"] / max(data_item["balls"], 1),
            data_item["wickets"] / 10,
            data_item["balls"] / 300
        ], dtype=torch.float32)
        non_match_state_features = []
        for k, v in data_item.items():
            if k not in ["runs", "wickets", "balls", "labels", "on_strike"]:
                non_match_state_features.append(v)
        n = len(non_match_state_features) // 2
        if n > 1:
            non_match_state_features[1] = non_match_state_features[1] / max(non_match_state_features[2], 1)
            non_match_state_features[4] = non_match_state_features[4] / max(non_match_state_features[5], 1)
        if data_item["on_strike"] == 1:
            n = len(non_match_state_features) // 2
            non_match_state_features = [*non_match_state_features[n:], *non_match_state_features[:n]]
        input_features = torch.cat([match_state_features, torch.tensor(non_match_state_features, dtype=torch.float32)])
        labels = torch.tensor(data_item["labels"])
        return {"x": input_features, "y": labels}