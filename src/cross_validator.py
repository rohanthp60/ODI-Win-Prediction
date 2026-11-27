try:
    from .train import evaluate, train_model
except ImportError as exc:
    if exc.name not in {"train", "src"}:
        raise
    from train import evaluate, train_model
from sklearn.model_selection import KFold
from torch.utils.data import DataLoader

def cv(model_params, 
       model,
       optimizer,
       data,
       dataset,
       scheduler=None,
       batch_size=32,
       epochs=10,
       device='cuda',
       learning_rate=0.001,
       k_fold_splits=[],
       dataset_options=[{}],
       data_loader_option={},
       save_path=None,
       ):
    if not k_fold_splits:
        kf = KFold(n_splits=5, shuffle=True, random_state=42)
        k_fold_splits = list(kf.split(data))
    fold_results = []
    for fold, (train_index, test_index) in enumerate(k_fold_splits):
        train_data = [data[i] for i in train_index]
        test_data = [data[i] for i in test_index]
        for dataset_option in dataset_options:
            train_dataset = dataset(**{**dataset_option, 'data': train_data})
            test_dataset = dataset(**{**dataset_option, 'data': test_data})
            train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, **data_loader_option)
            test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False, **data_loader_option)
            for model_param in model_params:
                model_instance = model(**model_param)
                optimizer_instance = optimizer(model_instance.parameters(), lr=learning_rate)
                trained_model, per_epoch_train_losses, per_epoch_test_losses = train_model(model_instance, train_loader, test_loader, optimizer_instance, epochs, device=device, scheduler=scheduler)
                eval_loss = evaluate(trained_model, test_loader, device=device)
                train_loss = evaluate(trained_model, train_loader, device=device)
                fold_results.append({
                    'model_params': model_param,
                    'eval_loss': eval_loss,
                    'train_loss': train_loss,
                    'per_epoch_train_losses': per_epoch_train_losses,
                    'per_epoch_test_losses': per_epoch_test_losses,
                    'fold': fold,
                    **dataset_option
                })

                if save_path:
                    import os
                    import json

                    with open(save_path, 'w') as f:
                        json.dump(fold_results, f, indent=4)
                    
    return fold_results