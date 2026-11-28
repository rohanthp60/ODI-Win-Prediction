import ast
import glob
import json
import math
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
REPORT = ROOT / "report"
TABLE_DIR = REPORT / "tables"
FIG_DIR = REPORT / "figures"

MODELS = [
    ("logistic", "Logistic (run-by-balls)", "#7f7f7f"),
    ("mlp", "MLP", "#1f77b4"),
    ("batter", "MLP + batter stats", "#ff7f0e"),
    ("lstm", "LSTM", "#2ca02c"),
]
INNING_LABELS = {"first": "First innings", "second": "Second innings"}


def load_json(path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def is_nan(value):
    return isinstance(value, float) and math.isnan(value)


def find_nulls(value, path, location="$"):
    found = []
    if value is None or is_nan(value):
        found.append((str(path), location))
    elif isinstance(value, dict):
        for key, item in value.items():
            found.extend(find_nulls(item, path, f"{location}.{key}"))
    elif isinstance(value, list):
        for i, item in enumerate(value):
            found.extend(find_nulls(item, path, f"{location}[{i}]"))
    return found


def save_table(name, df, title=None):
    csv_path = TABLE_DIR / f"{name}.csv"
    md_path = TABLE_DIR / f"{name}.md"
    df.to_csv(csv_path, index=False, lineterminator="\n")
    lines = [f"# {title}" , ""] if title else []
    lines.append(df.to_markdown(index=False))
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{title or name}")
    print(df.to_string(index=False))
    return csv_path, md_path


def append_table_note(name, note):
    md_path = TABLE_DIR / f"{name}.md"
    with md_path.open("a", encoding="utf-8") as f:
        f.write(f"\n{note}\n")
    print(note)


def mean_sd(values):
    values = np.asarray(values, dtype=float)
    if np.all(pd.isna(values)):
        return None
    valid = values[~pd.isna(values)]
    if len(valid) == 0:
        return None
    mean = np.mean(valid)
    sd = np.std(valid, ddof=1) if len(valid) > 1 else 0.0
    return mean, sd, len(valid)


def fmt_mean_sd(values, decimals=4):
    result = mean_sd(values)
    if result is None:
        return "null"
    mean, sd, n = result
    if n < 5:
        return f"{mean:.{decimals}f} ± {sd:.{decimals}f} (n={n})"
    return f"{mean:.{decimals}f} ± {sd:.{decimals}f}"


def metric_file(model_key, innings):
    suffix = "batter" if model_key == "batter" else model_key
    if suffix == "batter":
        name = f"mlp_{innings}_batters.json"
    else:
        name = f"{model_key}_{innings}.json"
    return RESULTS / "metrics" / name


def phase_file(model_key, innings):
    return metric_file(model_key, innings)


def bin_file(model_key, innings):
    if model_key == "batter":
        name = f"mlp_batters_{innings}.json"
    else:
        name = f"{model_key}_{innings}.json"
    return RESULTS / "probability_bins" / name


def perball_file(model_key, innings):
    if model_key == "batter":
        name = f"mlp_{innings}_batters.json"
    else:
        name = f"{model_key}_{innings}.json"
    return RESULTS / "loss_per_balls" / name


FIXED_CONFIGS = {
    "first": {
        "mlp": {"mid_dim": 32, "dropout": 0},
        "batter": {"batter_dim": 4, "mid_dim": 16, "dropout": 0},
        "lstm": {"input_dim": 8, "hidden_dim": 16, "mid_dim": 64, "dropout": 0.2},
    },
    "second": {
        "mlp": {"mid_dim": 32, "dropout": 0},
        "batter": {"batter_dim": 16, "mid_dim": 64, "dropout": 0},
        "lstm": {"input_dim": 8, "hidden_dim": 32, "mid_dim": 128, "dropout": 0.4},
    },
}

HISTORY_FILES = {
    ("mlp", "first"): "mlp_first_innings_win_prediction.json",
    ("mlp", "second"): "mlp_second_innings_win_prediction.json",
    ("batter", "first"): "mlp_first_batter_stats_cv.json",
    ("batter", "second"): "mlp_second_batter_stats_cv.json",
    ("lstm", "first"): "lstm_first_innings_win_prediction_runsbyballs.json",
    ("lstm", "second"): "lstm_second_innings_win_prediction.json",
}


def dict_matches(actual, expected):
    return all(actual.get(k) == v for k, v in expected.items())


def fixed_log_losses(model_key, innings):
    if model_key == "logistic":
        return np.asarray(load_json(RESULTS / "losses" / f"logistic_{innings}_losses.json")["Run by Balls"]["fold_losses"], dtype=float)

    history_path = RESULTS / "losses" / HISTORY_FILES[(model_key, innings)]
    records = load_json(history_path)
    expected = FIXED_CONFIGS[innings][model_key]
    matches = [
        r for r in records
        if r.get("rescale") is True
        and dict_matches(r.get("model_params", {}), expected)
    ]
    # Require exactly one eval_loss record for each fold.
    by_fold = {}
    for r in matches:
        fold = int(r["fold"])
        by_fold.setdefault(fold, []).append(r)
    if set(by_fold) != {0, 1, 2, 3, 4} or any(len(v) != 1 for v in by_fold.values()):
        raise RuntimeError(
            f"Loss history ambiguity: {history_path} for config {expected} "
            f"has fold record counts {[len(by_fold.get(i, [])) for i in range(5)]}"
        )
    return np.asarray([by_fold[i][0]["eval_loss"] for i in range(5)], dtype=float)


def sanity_metrics_and_nulls():
    null_locations = []
    metric_files = sorted((RESULTS / "metrics").glob("*.json"))
    for path in metric_files:
        data = load_json(path)
        null_locations.extend(find_nulls(data, path))
        if len(data) != 5:
            raise RuntimeError(f"Sanity 1 failed: {path} has {len(data)} folds, expected 5")
        for fold_index, fold in enumerate(data):
            phases = fold.get("phases")
            if not isinstance(phases, list) or len(phases) != 4:
                raise RuntimeError(
                    f"Sanity 1 failed: {path} fold {fold_index} has "
                    f"{len(phases) if isinstance(phases, list) else 'non-list'} phases, expected 4"
                )
            for key in ("accuracy", "f1_score", "precision", "recall", "auc"):
                if key not in fold:
                    raise RuntimeError(f"Sanity 1 failed: missing {key} in {path} fold {fold_index}")
            overall_accuracy = fold["accuracy"]
            phase0_accuracy = phases[0].get("accuracy")
            if overall_accuracy is not None and phase0_accuracy is not None:
                if overall_accuracy == phase0_accuracy:
                    raise RuntimeError(
                        f"Sanity 1 failed: phase 0 differs from overall required in {path} fold {fold_index}"
                    )
            for key in ("accuracy", "f1_score", "precision", "recall", "auc"):
                overall = fold.get(key)
                phase0 = phases[0].get(key)
                if overall is not None and phase0 is not None and overall == phase0:
                    raise RuntimeError(
                        f"Sanity 1 failed: phase 0 {key} differs from overall required "
                        f"in {path} fold {fold_index}"
                    )

    return null_locations


def sanity_calibration():
    totals = {}
    per_fold_totals = {}
    for innings in ("first", "second"):
        totals[innings] = {}
        per_fold_totals[innings] = {}
        for model_key, _, _ in MODELS:
            path = bin_file(model_key, innings)
            folds = load_json(path)
            if len(folds) != 5:
                raise RuntimeError(f"Calibration sanity failed: {path} has {len(folds)} folds")
            fold_totals = []
            for fold in folds:
                count = sum(b["counts"] for b in fold["bins"] if b["counts"] is not None)
                fold_totals.append(count)
            totals[innings][model_key] = sum(fold_totals)
            per_fold_totals[innings][model_key] = fold_totals

        model_totals = set(totals[innings].values())
        expected = 604467 if innings == "first" else 526830
        if model_totals != {expected}:
            raise RuntimeError(
                f"Sanity 2 failed: {innings} summed bin totals {totals[innings]}, expected {expected}"
            )
        for model_key, _, _ in MODELS:
            if per_fold_totals[innings][model_key] != per_fold_totals[innings]["logistic"]:
                raise RuntimeError(
                    f"Sanity 2 failed: {innings} per-fold bin totals differ for {model_key}: "
                    f"{per_fold_totals[innings][model_key]} vs "
                    f"{per_fold_totals[innings]['logistic']}"
                )
    return per_fold_totals


def notebook_configs():
    result = {}
    notebooks = {
        "11_evaluation_metrics.ipynb": {},
        "12_probability_bins.ipynb": {},
    }
    names = {
        "11_evaluation_metrics.ipynb": [
            "mlp_first_config", "mlp_second_config", "batter_first_config",
            "batter_second_config", "lstm_first_config", "lstm_second_config",
        ],
        "12_probability_bins.ipynb": ["mlp_configs", "batter_mlp_configs", "lstm_configs"],
    }
    for notebook_name in notebooks:
        nb = load_json(ROOT / "notebooks" / notebook_name)
        assignments = {}
        for cell in nb["cells"]:
            if cell.get("cell_type") != "code":
                continue
            source = "".join(cell.get("source", []))
            try:
                tree = ast.parse(source)
            except SyntaxError:
                continue
            for node in tree.body:
                if isinstance(node, ast.Assign) and len(node.targets) == 1:
                    target = node.targets[0]
                    if isinstance(target, ast.Name) and target.id in names[notebook_name]:
                        try:
                            assignments[target.id] = ast.literal_eval(node.value)
                        except Exception:
                            pass
        if notebook_name == "11_evaluation_metrics.ipynb":
            result["11_evaluation_metrics.ipynb"] = assignments
        else:
            result["12_probability_bins.ipynb"] = assignments
    return result


def format_config(config):
    if not config:
        return "{}"
    return ", ".join(f"{k}={v}" for k, v in config.items())


def main():
    print("Sanity 1: validating metric fold and phase counts")
    null_locations = sanity_metrics_and_nulls()

    print("Sanity 2: validating probability-bin totals")
    per_fold_bin_totals = sanity_calibration()
    print("  first innings totals: 604467 each model")
    print("  second innings totals: 526830 each model")
    for innings in ("first", "second"):
        print(f"  {innings} per-fold totals:", per_fold_bin_totals[innings]["logistic"])

    print("\nSanity 3: configurations used by notebooks")
    notebook_configs_data = notebook_configs()
    config_rows = []
    m11 = notebook_configs_data["11_evaluation_metrics.ipynb"]
    m12 = notebook_configs_data["12_probability_bins.ipynb"]
    for innings in ("first", "second"):
        config_rows.extend([
            ["Logistic", INNING_LABELS[innings], "11_evaluation_metrics.ipynb", "default / run by balls", ""],
            ["Logistic", INNING_LABELS[innings], "12_probability_bins.ipynb", "default", ""],
            ["MLP", INNING_LABELS[innings], "11_evaluation_metrics.ipynb",
             format_config(m11.get(f"mlp_{innings}_config", {})), "10 epochs"],
            ["MLP", INNING_LABELS[innings], "12_probability_bins.ipynb",
             format_config(m12.get("mlp_configs", {}).get(innings, {})), "10 epochs"],
            ["MLP + batter stats", INNING_LABELS[innings], "11_evaluation_metrics.ipynb",
             format_config(m11.get(f"batter_{innings}_config", {})), "10 epochs"],
            ["MLP + batter stats", INNING_LABELS[innings], "12_probability_bins.ipynb",
             format_config(m12.get("batter_mlp_configs", {}).get(innings, {})), "10 epochs"],
            ["LSTM", INNING_LABELS[innings], "11_evaluation_metrics.ipynb",
             format_config(m11.get(f"lstm_{innings}_config", {})), "100 epochs"],
            ["LSTM", INNING_LABELS[innings], "12_probability_bins.ipynb",
             format_config(m12.get("lstm_configs", {}).get(innings, {})), "10 epochs"],
        ])
    config_df = pd.DataFrame(config_rows, columns=["Model", "Innings", "Notebook", "Config", "Epochs"])
    save_table("t6_setup_config_used", config_df, "T6 (c) Configurations used by notebooks")

    # Add every null/NaN found in inputs used.
    used_paths = sorted(set(
        list((RESULTS / "metrics").glob("*.json"))
        + list((RESULTS / "losses").glob("*.json"))
        + list((RESULTS / "probability_bins").glob("*.json"))
        + list((RESULTS / "loss_per_balls").glob("*.json"))
    ))
    print("\nSanity 4: null or NaN inventory")
    null_locations = []
    for path in used_paths:
        null_locations.extend(find_nulls(load_json(path), path))
    null_locations = sorted(set(null_locations))
    if not null_locations:
        print("  None")
    else:
        for path, location in null_locations:
            print(f"  {path}: {location}")

    print("\nPer-ball coordinates")
    reversed_files = []
    for innings in ("first", "second"):
        for model_key, _, _ in MODELS:
            path = perball_file(model_key, innings)
            coordinate = "balls played" if innings == "first" else "balls left"
            print(f"  stored order retained ({coordinate}): {path}")

    metrics = {}
    for innings in ("first", "second"):
        metrics[innings] = {}
        for model_key, _, _ in MODELS:
            metrics[innings][model_key] = load_json(metric_file(model_key, innings))

    raw_log_losses = {}
    print("\nT2b baseline check: Logistic (raw) fold losses")
    for innings, expected_mean in (("first", 0.6046), ("second", 0.3886)):
        path = RESULTS / "losses" / f"logistic_{innings}_losses.json"
        raw_log_losses[innings] = np.asarray(load_json(path)["Raw"]["fold_losses"], dtype=float)
        actual_mean = float(np.mean(raw_log_losses[innings]))
        print(
            f"  {INNING_LABELS[innings]}: "
            f"{', '.join(f'{loss:.4f}' for loss in raw_log_losses[innings])}; "
            f"mean={actual_mean:.4f}"
        )
        if round(actual_mean, 4) != expected_mean:
            raise RuntimeError(
                f"Logistic (raw) mean loss check failed for {innings}: "
                f"{actual_mean:.10f} != {expected_mean:.4f}"
            )

    # T1, T2, T3, T4, T5.
    odd_notes = []
    t2_lookup = {}
    t2b_lookup = {}
    t4b_five_of_five = []
    t2b_five_of_five = []
    for innings in ("first", "second"):
        label = INNING_LABELS[innings]
        main_rows = []
        for model_key, model_name, _ in MODELS:
            folds = metrics[innings][model_key]
            loss = fixed_log_losses(model_key, innings)
            auc = [f["auc"] for f in folds]
            accuracy = [f["accuracy"] for f in folds]
            main_rows.append({
                "Model": model_name,
                "log loss": fmt_mean_sd(loss),
                "AUC": fmt_mean_sd(auc),
                "accuracy": fmt_mean_sd(accuracy),
            })
        t1 = pd.DataFrame(main_rows)
        logistic_raw_path = RESULTS / "losses" / f"logistic_{innings}_losses.json"
        raw_loss = np.asarray(load_json(logistic_raw_path)["Raw"]["fold_losses"], dtype=float)
        raw_row = pd.DataFrame([{
            "Model": "Logistic (raw) — log loss only",
            "log loss": fmt_mean_sd(raw_loss),
            "AUC": "",
            "accuracy": "",
        }])
        t1 = pd.concat([t1, raw_row], ignore_index=True)
        save_table(f"T1_main_results_{innings}", t1, f"T1 Main results - {label}")
        best_values = {}
        loss_values = [np.mean(fixed_log_losses(k, innings)) for k, _, _ in MODELS]
        auc_values = [np.mean([f["auc"] for f in metrics[innings][k]]) for k, _, _ in MODELS]
        acc_values = [np.mean([f["accuracy"] for f in metrics[innings][k]]) for k, _, _ in MODELS]
        best_values["log loss"] = fmt_mean_sd(
            fixed_log_losses(MODELS[int(np.argmin(loss_values))][0], innings)
        )
        best_values["AUC"] = fmt_mean_sd([
            f["auc"] for f in metrics[innings][MODELS[int(np.argmax(auc_values))][0]]
        ])
        best_values["accuracy"] = fmt_mean_sd([
            f["accuracy"] for f in metrics[innings][MODELS[int(np.argmax(acc_values))][0]]
        ])
        md_path = TABLE_DIR / f"T1_main_results_{innings}.md"
        md_text = md_path.read_text(encoding="utf-8")
        for column, value in best_values.items():
            md_text = md_text.replace(f"| {value} |", f"| **{value}** |")
        md_path.write_text(md_text, encoding="utf-8")
        print("Footnote: threshold 0.5; Logistic (raw) log-loss row:")
        print(raw_row.to_string(index=False))

        paired_rows = []
        baseline_loss = fixed_log_losses("logistic", innings)
        baseline_auc = np.asarray([f["auc"] for f in metrics[innings]["logistic"]], dtype=float)
        baseline_acc = np.asarray([f["accuracy"] for f in metrics[innings]["logistic"]], dtype=float)
        for model_key, model_name, _ in MODELS[1:]:
            loss = fixed_log_losses(model_key, innings)
            auc = np.asarray([f["auc"] for f in metrics[innings][model_key]], dtype=float)
            acc = np.asarray([f["accuracy"] for f in metrics[innings][model_key]], dtype=float)
            ll_imp = baseline_loss - loss
            auc_imp = auc - baseline_auc
            acc_imp = acc - baseline_acc
            row = {"Model": model_name}
            t2_lookup.setdefault(innings, {})[model_key] = {}
            for name, imp in (("log_loss", ll_imp), ("AUC", auc_imp), ("accuracy", acc_imp)):
                for i, value in enumerate(imp, start=1):
                    row[f"{name} fold {i}"] = f"{value:.4f}"
                row[f"{name} mean"] = f"{np.mean(imp):.4f}"
                row[f"{name} folds better"] = f"{np.sum(imp > 0)}/{len(imp)}"
                t2_lookup[innings][model_key][name] = {
                    "mean": f"{np.mean(imp):.4f}",
                    "better": f"{np.sum(imp > 0)}/{len(imp)}",
                    "values": np.asarray(imp, dtype=float).copy(),
                }
            paired_rows.append(row)
        save_table(f"T2_paired_comparison_{innings}", pd.DataFrame(paired_rows),
                   f"T2 Paired comparison with baseline - {label}")
        print("Footnote: no p-values are given because the folds share training data; uncertainty is across 5 folds only.")

        t2b_rows = []
        t2b_lookup[innings] = {}
        for model_key, model_name, _ in MODELS[1:]:
            improvement = raw_log_losses[innings] - fixed_log_losses(model_key, innings)
            better = int(np.sum(improvement > 0))
            row = {"Model": model_name}
            for fold_index, value in enumerate(improvement, start=1):
                row[f"Fold {fold_index} improvement"] = f"{value:.4f}"
            mean_value = f"{np.mean(improvement):.4f}"
            better_value = f"{better}/5"
            row["Mean improvement"] = mean_value
            row["Folds better"] = better_value
            t2b_rows.append(row)
            t2b_lookup[innings][model_key] = {
                "mean": mean_value,
                "better": better_value,
                "values": improvement.copy(),
            }
            if better == 5:
                t2b_five_of_five.append(f"{label}: {model_name} (log loss)")
        t2b_name = f"T2b_raw_log_loss_improvement_{innings}"
        save_table(
            t2b_name,
            pd.DataFrame(t2b_rows),
            f"T2b Log-loss improvement over Logistic (raw) - {label}",
        )
        append_table_note(
            t2b_name,
            "Footnote: Raw is the lower-log-loss logistic variant in the first innings; "
            "run-by-balls is lower in the second innings. In the second innings, "
            "this table is shown for completeness.",
        )
        t2b_ties = sum(
            int(np.sum(values == 0))
            for item in t2b_lookup[innings].values()
            for values in [item["values"]]
        )
        print(
            f"Note: T2b {label}: no nulls; {t2b_ties} exact fold ties; "
            "folds better counts strict positive improvements."
        )

        per_fold_rows = []
        for model_key, model_name, _ in MODELS:
            folds = metrics[innings][model_key]
            losses = fixed_log_losses(model_key, innings)
            for i, fold in enumerate(folds, start=1):
                per_fold_rows.append({
                    "Model": model_name,
                    "Fold": i,
                    "log loss": f"{losses[i-1]:.4f}",
                    "accuracy": f"{fold['accuracy']:.4f}",
                    "F1": f"{fold['f1_score']:.4f}",
                    "precision": f"{fold['precision']:.4f}",
                    "recall": f"{fold['recall']:.4f}",
                    "AUC": f"{fold['auc']:.4f}",
                })
        save_table(f"T3_per_fold_results_{innings}", pd.DataFrame(per_fold_rows),
                   f"T3 Per-fold results - {label}")

        phase_rows = []
        for model_key, model_name, _ in MODELS:
            folds = metrics[innings][model_key]
            row = {"Model": model_name}
            for phase_index in range(4):
                auc_vals = [fold["phases"][phase_index].get("auc") for fold in folds]
                acc_vals = [fold["phases"][phase_index].get("accuracy") for fold in folds]
                for name, vals in (("AUC", auc_vals), ("accuracy", acc_vals)):
                    result = mean_sd(vals)
                    if result is None:
                        row[f"{name} phase {phase_index+1}"] = "null"
                    else:
                        mean, sd, n = result
                        suffix = f" (n={n})" if n < 5 else ""
                        row[f"{name} phase {phase_index+1}"] = f"{mean:.4f} ± {sd:.4f}{suffix}"
                        if n < 5:
                            odd_notes.append(f"{label} T4 {model_name} phase {phase_index+1} {name}: n={n}")
            phase_rows.append(row)
        save_table(f"T4_phase_results_{innings}", pd.DataFrame(phase_rows),
                   f"T4 Phase results - {label}")

        t4b_rows = []
        t4b_skipped = []
        t4b_ties = 0
        baseline_phases = metrics[innings]["logistic"]
        for model_key, model_name, _ in MODELS[1:]:
            model_folds = metrics[innings][model_key]
            for phase_index in range(4):
                row = {"Model": model_name, "Phase": phase_index + 1}
                for metric_name, metric_key in (("AUC", "auc"), ("Accuracy", "accuracy")):
                    improvements = []
                    formatted_folds = []
                    skipped_folds = []
                    for fold_index in range(5):
                        baseline_value = baseline_phases[fold_index]["phases"][phase_index].get(metric_key)
                        model_value = model_folds[fold_index]["phases"][phase_index].get(metric_key)
                        if (
                            baseline_value is None
                            or model_value is None
                            or not math.isfinite(float(baseline_value))
                            or not math.isfinite(float(model_value))
                        ):
                            formatted_folds.append("—")
                            skipped_folds.append(fold_index + 1)
                            continue
                        improvement = float(model_value) - float(baseline_value)
                        improvements.append(improvement)
                        formatted_folds.append(f"{improvement:.4f}")
                    if not improvements:
                        mean_display = "null (n=0)"
                        folds_better = "0/5"
                    else:
                        mean_value = float(np.mean(improvements))
                        mean_display = f"{mean_value:.4f} (n={len(improvements)})"
                        folds_better_count = int(np.sum(np.asarray(improvements) > 0))
                        folds_better = f"{folds_better_count}/5"
                        t4b_ties += int(np.sum(np.asarray(improvements) == 0))
                        if folds_better_count == 5 and len(improvements) == 5:
                            t4b_five_of_five.append(
                                f"{label}: {model_name}, phase {phase_index + 1}, {metric_name}"
                            )
                    for fold_index, value in enumerate(formatted_folds, start=1):
                        row[f"{metric_name} fold {fold_index}"] = value
                    row[f"{metric_name} mean"] = mean_display
                    row[f"{metric_name} folds better"] = folds_better
                    if skipped_folds:
                        t4b_skipped.append(
                            f"{model_name} phase {phase_index + 1} {metric_name}: "
                            f"folds {','.join(map(str, skipped_folds))}"
                        )
                t4b_rows.append(row)
        t4b_name = f"T4b_paired_phase_differences_{innings}"
        save_table(
            t4b_name,
            pd.DataFrame(t4b_rows),
            f"T4b Paired phase differences vs Logistic (run-by-balls) - {label}",
        )
        append_table_note(
            t4b_name,
            "Footnote: raw logistic is not available here because metrics/ holds only "
            "the run-by-balls variant.",
        )
        skipped_note = (
            f"{len(t4b_skipped)} fold values skipped: " + "; ".join(t4b_skipped)
            if t4b_skipped
            else "No null phase values; all 5 folds included in every comparison."
        )
        print(
            f"Note: T4b {label}: {skipped_note} Exact fold ties={t4b_ties}; "
            "folds-better uses strict positive improvements, reported out of 5."
        )

        calibration_rows = []
        for model_key, model_name, _ in MODELS:
            folds = load_json(bin_file(model_key, innings))
            fold_eces = []
            pooled_counts = []
            pooled_weighted_mean_prob = []
            pooled_weighted_fraction1 = []
            for fold in folds:
                bins = fold["bins"]
                N = sum(b["counts"] for b in bins if b["counts"] is not None)
                ece = 0.0
                for b in bins:
                    c = b["counts"]
                    if c is not None and c > 0:
                        mp = b["mean_prob"]
                        frac = b["fraction1"]
                        if mp is None or frac is None or not math.isfinite(mp) or not math.isfinite(frac):
                            continue
                        ece += (c / N) * abs(frac - mp)
                fold_eces.append(ece)
                pooled_counts.append([b["counts"] for b in bins])
                pooled_weighted_mean_prob.append([
                    b["counts"] * b["mean_prob"] if b["counts"] and b["mean_prob"] is not None else 0.0
                    for b in bins
                ])
                pooled_weighted_fraction1.append([
                    b["counts"] * b["fraction1"] if b["counts"] and b["fraction1"] is not None else 0.0
                    for b in bins
                ])

            total_count = sum(sum(cs) for cs in pooled_counts)
            pooled_mean_prob = [
                sum(pooled_weighted_mean_prob[f][i] for f in range(5)) /
                sum(pooled_counts[f][i] for f in range(5) if pooled_counts[f][i] is not None)
                if sum(pooled_counts[f][i] for f in range(5) if pooled_counts[f][i] is not None) > 0 else None
                for i in range(10)
            ]
            pooled_fraction1 = [
                sum(pooled_weighted_fraction1[f][i] for f in range(5)) /
                sum(pooled_counts[f][i] for f in range(5) if pooled_counts[f][i] is not None)
                if sum(pooled_counts[f][i] for f in range(5) if pooled_counts[f][i] is not None) > 0 else None
                for i in range(10)
            ]
            pooled_ece = sum(
                (sum(pooled_counts[f][i] for f in range(5)) / total_count)
                * abs(pooled_fraction1[i] - pooled_mean_prob[i])
                for i in range(10)
                if pooled_fraction1[i] is not None and pooled_mean_prob[i] is not None
            )
            row = {"Model": model_name}
            for i, ece in enumerate(fold_eces, start=1):
                row[f"Fold {i} ECE"] = f"{ece:.4f}"
            row["Mean ECE ± SD"] = fmt_mean_sd(fold_eces)
            row["Pooled ECE"] = f"{pooled_ece:.4f}"
            calibration_rows.append(row)
        save_table(f"T5_calibration_{innings}", pd.DataFrame(calibration_rows),
                   f"T5 Calibration - {label}")

    # T7 summary rows reuse the formatted T2 and T2b comparison results.
    for innings in ("first", "second"):
        label = INNING_LABELS[innings]
        t7_rows = []
        for model_key, model_name, _ in MODELS[1:]:
            runby = t2_lookup[innings][model_key]
            t7_rows.append({
                "Model": model_name,
                "Compared with": "Logistic (run-by-balls)",
                "Log-loss mean improvement": runby["log_loss"]["mean"],
                "Log-loss folds better": runby["log_loss"]["better"],
                "AUC mean improvement": runby["AUC"]["mean"],
                "AUC folds better": runby["AUC"]["better"],
                "Accuracy mean improvement": runby["accuracy"]["mean"],
                "Accuracy folds better": runby["accuracy"]["better"],
            })
            if innings == "first":
                raw = t2b_lookup[innings][model_key]
                t7_rows.append({
                    "Model": model_name,
                    "Compared with": "Logistic (raw)",
                    "Log-loss mean improvement": raw["mean"],
                    "Log-loss folds better": raw["better"],
                    "AUC mean improvement": "",
                    "AUC folds better": "",
                    "Accuracy mean improvement": "",
                    "Accuracy folds better": "",
                })
        t7_name = f"T7_summary_of_claims_{innings}"
        save_table(
            t7_name,
            pd.DataFrame(t7_rows),
            f"T7 Summary of claims - {label}",
        )

        checks = []
        for model_index, (model_key, model_name, _) in enumerate(MODELS[1:]):
            runby_row = t7_rows[model_index * (2 if innings == "first" else 1)]
            reference = t2_lookup[innings][model_key]
            for metric_name, mean_column, better_column in (
                ("log_loss", "Log-loss mean improvement", "Log-loss folds better"),
                ("AUC", "AUC mean improvement", "AUC folds better"),
                ("accuracy", "Accuracy mean improvement", "Accuracy folds better"),
            ):
                if (
                    runby_row[mean_column] != reference[metric_name]["mean"]
                    or runby_row[better_column] != reference[metric_name]["better"]
                ):
                    raise RuntimeError(
                        f"T7 consistency check failed: {label}, {model_name}, {metric_name} "
                        "does not match T2"
                    )
                checks.append(f"{model_name}/{metric_name}=T2")
            if innings == "first":
                raw_row = t7_rows[model_index * 2 + 1]
                raw_reference = t2b_lookup[innings][model_key]
                if (
                    raw_row["Log-loss mean improvement"] != raw_reference["mean"]
                    or raw_row["Log-loss folds better"] != raw_reference["better"]
                ):
                    raise RuntimeError(
                        f"T7 consistency check failed: {label}, {model_name}, log loss "
                        "against Logistic (raw) does not match T2b"
                    )
                checks.append(f"{model_name}/log_loss vs raw=T2b")
        print(f"Check: every T7 value matches T2/T2b for {label}: " + "; ".join(checks))
        ties = sum(
            int(np.sum(t2_lookup[innings][model_key][metric_name]["values"] == 0))
            for model_key in t2_lookup[innings]
            for metric_name in ("log_loss", "AUC", "accuracy")
        )
        if innings == "first":
            ties += sum(
                int(np.sum(t2b_lookup[innings][model_key]["values"] == 0))
                for model_key in t2b_lookup[innings]
            )
        print(
            f"Note: T7 {label}: no nulls; {ties} exact fold ties across reported comparisons."
        )

    # T6 setup summary.
    class_count_lookup = {}
    for innings in ("first", "second"):
        total_count = sum(
            b["counts"]
            for fold in load_json(bin_file("logistic", innings))
            for b in fold["bins"]
        )
        positive = sum(
            b["counts"] * b["fraction1"]
            for fold in load_json(bin_file("logistic", innings))
            for b in fold["bins"]
        )
        class_count_lookup[innings] = f"class 1={positive:.2f}, class 0={total_count-positive:.2f}"

    setup_rows = [
        ["2,040 matches", "408 held out per fold", "First innings",
         "/".join(str(v) for v in per_fold_bin_totals["first"]["logistic"]),
         604467, class_count_lookup["first"]],
        ["2,040 matches", "408 held out per fold", "Second innings",
         "/".join(str(v) for v in per_fold_bin_totals["second"]["logistic"]),
         526830, class_count_lookup["second"]],
    ]
    setup_df = pd.DataFrame(setup_rows, columns=[
        "Matches", "Held out", "Innings", "Rows per fold", "Rows total", "Class counts"
    ])
    save_table("T6_setup_summary", setup_df, "T6 (a) Setup summary")

    fixed_rows = []
    for innings in ("first", "second"):
        for model_key, model_name, _ in MODELS:
            if model_key == "logistic":
                config = "Run by Balls"
                epochs = ""
            else:
                config = FIXED_CONFIGS[innings][model_key]
                epochs = "10" if model_key in ("mlp", "batter") else "100"
            fixed_rows.append({
                "Model": model_name,
                "Innings": INNING_LABELS[innings],
                "Fixed config": format_config(config) if isinstance(config, dict) else config,
                "Epochs": epochs,
            })
    save_table("T6_fixed_configs", pd.DataFrame(fixed_rows), "T6 (b) Fixed configurations")

    # Reconstruct class counts for T1 footnotes and print.
    class_count_rows = []
    for innings in ("first", "second"):
        folds = load_json(bin_file("logistic", innings))
        total_count = sum(b["counts"] for fold in folds for b in fold["bins"])
        positive = sum(
            b["counts"] * b["fraction1"]
            for fold in folds
            for b in fold["bins"]
            if b["counts"] is not None
            and b["fraction1"] is not None
        )
        negative = total_count - positive
        majority = max(positive, negative) / total_count
        class_count_rows.append({
            "Innings": INNING_LABELS[innings],
            "Class 1 count": f"{positive:.2f}",
            "Class 0 count": f"{negative:.2f}",
            "Majority-class accuracy": f"{majority:.4f}",
        })
    save_table("T1_class_counts", pd.DataFrame(class_count_rows), "T1 Majority-class accuracy from bin reconstruction")

    # Figures.
    plt.rcParams.update({"figure.dpi": 100})

    # F1 reliability diagrams
    # Create reliability plots with count strips beneath them.
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), gridspec_kw={"height_ratios": [4, 1], "hspace": 0.08})
    for col, innings in enumerate(("first", "second")):
        ax = axes[0, col]
        for model_key, model_name, color in MODELS:
            folds = load_json(bin_file(model_key, innings))
            total_counts = np.zeros(10)
            weighted_mean_probs = np.zeros(10)
            weighted_fraction1 = np.zeros(10)
            bin_labels = folds[0]["bins"]
            for fold in folds:
                for i, b in enumerate(fold["bins"]):
                    c = b["counts"]
                    if c is not None:
                        total_counts[i] += c
                        if b["mean_prob"] is not None:
                            weighted_mean_probs[i] += c * b["mean_prob"]
                        if b["fraction1"] is not None:
                            weighted_fraction1[i] += c * b["fraction1"]
            mask = total_counts > 0
            mean_prob = weighted_mean_probs[mask] / total_counts[mask]
            fraction1 = weighted_fraction1[mask] / total_counts[mask]
            ax.plot(mean_prob, fraction1, marker="o", label=model_name, color=color)
        ax.plot([0, 1], [0, 1], linestyle="--", color="black", label="Ideal")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_xlabel("Mean predicted probability")
        ax.set_ylabel("Observed fraction of label 1")
        ax.set_title(INNING_LABELS[innings])
        ax.grid(alpha=0.2)
        if col == 0:
            ax.legend(frameon=False)

        strip = axes[1, col]
        bin_centers = np.arange(10)
        width = 0.18
        for j, (model_key, model_name, color) in enumerate(MODELS):
            folds = load_json(bin_file(model_key, innings))
            counts = np.zeros(10)
            for fold in folds:
                for i, b in enumerate(fold["bins"]):
                    counts[i] += b["counts"]
            strip.bar(bin_centers + (j - 1.5) * width, counts, width=width, color=color)
        strip.set_yscale("log")
        strip.set_xticks(bin_centers)
        strip.set_xticklabels([f"{i/10:.1f}" for i in range(10)], rotation=45)
        strip.set_xlabel("Probability bin")
        strip.set_ylabel("Count (log)")
    savefig("F1_reliability_diagram", fig)

    # F2 Loss by ball
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
    for col, innings in enumerate(("first", "second")):
        ax = axes[col]
        for model_key, model_name, color in MODELS:
            folds = load_json(perball_file(model_key, innings))
            means = np.asarray([fold["means"] for fold in folds], dtype=float)
            averaged_across_folds = np.mean(means, axis=0)
            smoothed = pd.Series(averaged_across_folds).rolling(window=7, center=True, min_periods=1).mean().to_numpy()
            min_fold = np.min(means, axis=0)
            max_fold = np.max(means, axis=0)
            min_smoothed = pd.Series(min_fold).rolling(window=7, center=True, min_periods=1).mean().to_numpy()
            max_smoothed = pd.Series(max_fold).rolling(window=7, center=True, min_periods=1).mean().to_numpy()
            ax.plot(np.arange(301), smoothed, label=model_name, color=color)
            ax.fill_between(np.arange(301), min_smoothed, max_smoothed, color=color, alpha=0.12)
        ax.set_xlim(0, 300)
        ax.set_xlabel("Balls played" if innings == "first" else "Balls left")
        ax.set_title(INNING_LABELS[innings])
        ax.grid(alpha=0.2)
    axes[0].set_ylabel("Mean per-ball loss")
    axes[1].legend(frameon=False)
    fig.text(0.5, -0.02,
             "Centered rolling mean, window 7 (min_periods=1); band is min to max across 5 folds.",
             ha="center")
    savefig("F2_loss_by_ball", fig)

    # F3 Loss difference by ball
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
    for col, innings in enumerate(("first", "second")):
        ax = axes[col]
        baseline_folds = load_json(perball_file("logistic", innings))
        baseline_means = np.asarray([f["means"] for f in baseline_folds], dtype=float)
        for model_key, model_name, color in MODELS[1:]:
            folds = load_json(perball_file(model_key, innings))
            means = np.asarray([f["means"] for f in folds], dtype=float)
            diff = np.mean(baseline_means - means, axis=0)
            diff = pd.Series(diff).rolling(window=7, center=True, min_periods=1).mean().to_numpy()
            ax.plot(np.arange(301), diff, label=model_name, color=color)
        ax.axhline(0, linestyle="--", color="black", linewidth=1)
        ax.set_xlim(0, 300)
        ax.set_xlabel("Balls played" if innings == "first" else "Balls left")
        ax.set_title(INNING_LABELS[innings])
        ax.grid(alpha=0.2)
    axes[0].set_ylabel("Baseline loss minus model loss")
    axes[1].legend(frameon=False)
    fig.text(0.5, -0.02,
             "Centered rolling mean, window 7 (min_periods=1); positive means the model beats baseline.",
             ha="center")
    savefig("F3_loss_difference_by_ball", fig)

    # F4 paired fold differences
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True)
    fold_positions = np.arange(1, 6)
    bar_width = 0.24
    for row_index, quantity in enumerate(("log loss", "AUC")):
        for col, innings in enumerate(("first", "second")):
            ax = axes[row_index, col]
            baseline_loss = fixed_log_losses("logistic", innings)
            baseline_auc = np.asarray([f["auc"] for f in metrics[innings]["logistic"]], dtype=float)
            for model_index, (model_key, model_name, color) in enumerate(MODELS[1:]):
                if quantity == "log loss":
                    imp = baseline_loss - fixed_log_losses(model_key, innings)
                else:
                    imp = np.asarray([f["auc"] for f in metrics[innings][model_key]], dtype=float) - baseline_auc
                offset = (model_index - 1) * bar_width
                ax.bar(fold_positions + offset, imp, width=bar_width, color=color, label=model_name)
            ax.axhline(0, color="black", linestyle="--", linewidth=1)
            ax.set_xticks(fold_positions)
            ax.set_xlim(0.5, 5.5)
            ax.set_xlabel("Fold")
            ax.set_ylabel(f"{quantity} improvement")
            ax.set_title(INNING_LABELS[innings])
            ax.grid(alpha=0.2)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    axes[0, 0].legend(
        handles, labels, frameon=False, loc="lower center",
        bbox_to_anchor=(1.05, 1.2), ncol=3,
    )
    fig.subplots_adjust(top=0.86)
    savefig("F4_paired_fold_differences", fig, use_tight_layout=False)

    # F5 phase AUC
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
    phases = ["0–60", "61–150", "151–240", "241–300"]
    x = np.arange(4)
    width = 0.18
    for col, innings in enumerate(("first", "second")):
        ax = axes[col]
        for j, (model_key, model_name, color) in enumerate(MODELS):
            means = []
            sds = []
            for phase_index in range(4):
                vals = [fold["phases"][phase_index].get("auc") for fold in metrics[innings][model_key]]
                result = mean_sd(vals)
                if result is None:
                    means.append(np.nan)
                    sds.append(0)
                else:
                    mean, sd, n = result
                    means.append(mean)
                    sds.append(sd)
            ax.bar(x + (j - 1.5) * width, means, width=width, yerr=sds,
                   color=color, label=model_name, capsize=2)
        ax.set_xticks(x)
        ax.set_xticklabels(phases)
        ax.set_ylim(0.5, 1.0)
        ax.set_xlabel("Phase (balls played)")
        ax.set_ylabel("Mean AUC")
        ax.set_title(INNING_LABELS[innings])
        ax.grid(axis="y", alpha=0.2)
    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, loc="upper center", ncol=4,
               bbox_to_anchor=(0.5, 0.99))
    savefig("F5_phase_auc", fig, layout_rect=(0, 0, 1, 0.82))

    # F6 training curves
    fig, axes = plt.subplots(3, 2, figsize=(12, 12))
    fig_index = 0
    for innings in ("first", "second"):
        for model_key, model_name, color in (MODELS[2], MODELS[1], MODELS[3]):  # batter, mlp, lstm
            if model_key not in ("mlp", "batter", "lstm"):
                continue
            ax = axes[fig_index // 2, fig_index % 2]
            fig_index += 1
            history_path = RESULTS / "losses" / HISTORY_FILES[(model_key, innings)]
            records = load_json(history_path)
            expected = FIXED_CONFIGS[innings][model_key]
            matches = [r for r in records if r.get("rescale") is True
                       and dict_matches(r.get("model_params", {}), expected)]
            by_fold = {}
            for r in matches:
                by_fold.setdefault(int(r["fold"]), r)
            train = np.asarray([by_fold[i]["per_epoch_train_losses"] for i in range(5)])
            test = np.asarray([by_fold[i]["per_epoch_test_losses"] for i in range(5)])
            epochs = np.arange(1, train.shape[1] + 1)
            ax.plot(epochs, np.mean(train, axis=0), label="Train", color="#1f77b4")
            ax.plot(epochs, np.mean(test, axis=0), label="Test", color="#d62728")
            ax.set_title(f"{model_name} - {INNING_LABELS[innings]}")
            ax.set_xlabel("Epoch")
            ax.set_ylabel("Loss")
            ax.grid(alpha=0.2)
            ax.legend(frameon=False)
    savefig("F6_training_curves", fig)

    print("\nOutput files")
    output_paths = sorted([*TABLE_DIR.glob("*"), *FIG_DIR.glob("*")])
    for path in output_paths:
        print(path)

    print("\nTable/figure notes")
    print("- Per-ball arrays retained in stored order: first innings = balls played; second innings = balls left.")
    print("- F4 uses grouped bars for fold-level improvements by neural model.")
    if odd_notes:
        for note in odd_notes:
            print(f"- {note}")
    else:
        print("- No cells had n<5.")
    if not null_locations:
        print("- No null or NaN values found in used inputs.")
    else:
        print(f"- Found {len(null_locations)} null/NaN locations in used inputs.")
    print("\nT2b/T4b cells with folds better = 5/5")
    all_five_of_five = t2b_five_of_five + t4b_five_of_five
    if all_five_of_five:
        for item in all_five_of_five:
            print(f"- {item}")
    else:
        print("- None")


def savefig(name, fig, layout_rect=None, use_tight_layout=True):
    png = FIG_DIR / f"{name}.png"
    pdf = FIG_DIR / f"{name}.pdf"
    if use_tight_layout:
        fig.tight_layout(rect=layout_rect)
    fig.savefig(png, dpi=300, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
