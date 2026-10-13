from torch.utils.data import Dataset
import torch

class SecondInningsDataset(Dataset):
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
        data_item = self.data[idx]
        input_features = torch.tensor([data_item[k] / (self.rescale_values[k] if self.rescale else 1)
                                       for k in ["runs", "wickets", "balls"]], dtype=torch.float32)
        labels = torch.tensor(data_item["labels"], dtype=torch.float32)
        return { "input": input_features, "labels": labels }

class SecondInningsDatasetLSTM(Dataset):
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
        innings_data = self.data[idx]['innings']
        if self.rescale:
            innings_data = innings_data / self.rescale_tensor
        return {'innings': innings_data,
                'labels': self.data[idx]['labels']}