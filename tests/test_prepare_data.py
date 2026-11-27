from src.data.prepare_data import DatasetLoad


def test_features_keep_state_dict_shape_for_label_insertion():
    match = {
        "innings": [
            {
                "team": "Team A",
                "overs": [{"deliveries": [{"runs": {"total": 4}}]}],
            },
            {
                "team": "Team B",
                "overs": [{"deliveries": [{"runs": {"total": 2}}]}],
                "target": {"runs": 4, "overs": 50},
            },
        ],
        "info": {"outcome": {"winner": "Team A"}},
    }
    features = ["runs", "balls", "wickets", "on_strike"]

    loader = DatasetLoad([match])
    first_innings, second_innings = loader.get_data_non_sequential(features=features)

    assert first_innings == [
        {"runs": 0, "balls": 0, "wickets": 0, "on_strike": 0, "labels": 1},
        {"runs": 4, "balls": 1, "wickets": 0, "on_strike": 0, "labels": 1},
    ]
    assert second_innings == [
        {"runs": 4, "balls": 300, "wickets": 10, "on_strike": 0, "labels": 1},
        {"runs": 2, "balls": 299, "wickets": 10, "on_strike": 0, "labels": 1},
    ]


def test_kfold_split_indices_use_flattened_match_offsets():
    data = [[{"state": match_index, "step": step} for step in range(length)]
            for match_index, length in enumerate([3, 5, 2, 4, 6])]

    splits = DatasetLoad([]).kfold_split_indices(data)
    all_indices = set(range(sum(map(len, data))))

    for train_indices, test_indices in splits:
        assert not set(train_indices) & set(test_indices)
        assert set(train_indices) | set(test_indices) == all_indices
