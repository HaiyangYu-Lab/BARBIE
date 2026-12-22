import argparse
import json
import math
import os
import statistics
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.stats as st


INDICATOR_NAMES = [
    'max_row_minus_col_mean',
    'max_col_minus_row_mean',
    'max_row_mean',
    'max_col_mean',
    'min_row_mean',
    'min_col_mean',
    'max_rcs',
    'min_rcs',
    'mean_rcs',
    'std_rcs',
    'coef_variation',
    'mode_rcs',
    'skew_rcs',
    'kurtosis_rcs',
    'range_rcs',
]


def load_csv(path):
    data = pd.read_csv(path).values
    return np.asarray(data[:, 1:], dtype=float)


def safe_mode(values):
    try:
        return statistics.mode(values)
    except statistics.StatisticsError:
        return values[0]


def compute_indicators(data_record):
    n_cls = data_record.shape[0]
    data_row_mean = np.zeros(n_cls)
    data_column_mean = np.zeros(n_cls)
    values = []

    for row_i in range(n_cls):
        for column_i in range(n_cls):
            if row_i != column_i:
                value = data_record[row_i, column_i]
                data_row_mean[row_i] += value
                data_column_mean[column_i] += value
                values.append(value)

    data_row_mean /= max(n_cls - 1, 1)
    data_column_mean /= max(n_cls - 1, 1)
    values = np.asarray(values, dtype=float)
    data_meaning = float(np.mean(values)) if len(values) else 0.0
    data_standard_deviation = float(np.std(values)) if len(values) else 0.0

    data_for_stats = np.array(data_record, copy=True)
    for row_i in range(n_cls):
        data_for_stats[row_i, row_i] = np.sum(data_record[row_i]) / max(n_cls - 1, 1)
    flat = data_for_stats.flatten().tolist()

    if data_meaning != 0:
        coef_variation = data_standard_deviation / data_meaning
    else:
        coef_variation = 0.0

    indicators = [
        float(np.max(data_row_mean - data_column_mean)),
        float(np.max(data_column_mean - data_row_mean)),
        float(np.max(data_row_mean)),
        float(np.max(data_column_mean)),
        float(np.min(data_row_mean)),
        float(np.min(data_column_mean)),
        float(np.max(data_for_stats)),
        float(np.min(data_for_stats)),
        data_meaning,
        data_standard_deviation,
        float(coef_variation),
        float(safe_mode(flat)),
        float(st.skew(data_for_stats.flatten())),
        float(st.kurtosis(data_for_stats.flatten())),
        float(np.max(data_for_stats) - np.min(data_for_stats)),
    ]
    return np.nan_to_num(np.asarray(indicators, dtype=float), nan=0.0, posinf=0.0, neginf=0.0)


def label_from_name(name):
    if name.startswith('benign'):
        return 0
    return 1


def attack_from_name(name):
    if name.startswith('benign'):
        return 'benign'
    if name.startswith('poisoned_'):
        rest = name[len('poisoned_'):]
        if rest.startswith('poisoned_'):
            rest = rest[len('poisoned_'):]
        return rest.split('_poisoned_')[0].split('_')[0]
    if name.startswith('agnostic'):
        return 'agnostic'
    if name.startswith('specific'):
        return 'specific'
    return 'poisoned'


def rank_auc(labels, scores):
    labels = np.asarray(labels, dtype=int)
    scores = np.asarray(scores, dtype=float)
    pos = labels == 1
    neg = labels == 0
    n_pos = int(np.sum(pos))
    n_neg = int(np.sum(neg))
    if n_pos == 0 or n_neg == 0:
        return None
    order = np.argsort(scores)
    ranks = np.empty(len(scores), dtype=float)
    i = 0
    while i < len(scores):
        j = i
        while j + 1 < len(scores) and scores[order[j + 1]] == scores[order[i]]:
            j += 1
        avg_rank = (i + 1 + j + 1) / 2.0
        ranks[order[i:j + 1]] = avg_rank
        i = j + 1
    sum_pos_ranks = float(np.sum(ranks[pos]))
    return (sum_pos_ranks - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--rcs_dir', required=True)
    parser.add_argument('--output_csv', required=True)
    parser.add_argument('--summary_json', default=None)
    parser.add_argument('--eps', type=float, default=1e-8)
    args = parser.parse_args()

    rcs_dir = Path(args.rcs_dir)
    rows = []
    for path in sorted(rcs_dir.glob('*.csv')):
        indicators = compute_indicators(load_csv(path))
        row = {
            'model_file': path.name,
            'label': label_from_name(path.name),
            'attack': attack_from_name(path.name),
        }
        for name, value in zip(INDICATOR_NAMES, indicators):
            row[name] = float(value)
        rows.append(row)

    if not rows:
        raise RuntimeError(f'No RCS csv files found under {rcs_dir}')

    df = pd.DataFrame(rows)
    benign_df = df[df['label'] == 0]
    if benign_df.empty:
        raise RuntimeError('At least one benign RCS csv is required to build anomaly scores')

    indicator_matrix = df[INDICATOR_NAMES].to_numpy(dtype=float)
    benign_matrix = benign_df[INDICATOR_NAMES].to_numpy(dtype=float)
    benign_mean = np.mean(benign_matrix, axis=0)
    benign_std = np.std(benign_matrix, axis=0)
    benign_min = np.min(benign_matrix, axis=0)
    benign_max = np.max(benign_matrix, axis=0)

    z = np.abs((indicator_matrix - benign_mean) / (benign_std + args.eps))
    upper = np.maximum(indicator_matrix - benign_max, 0.0) / (np.abs(benign_max) + args.eps)
    lower = np.maximum(benign_min - indicator_matrix, 0.0) / (np.abs(benign_min) + args.eps)
    boundary = np.maximum(upper, lower)

    df['score_z_max'] = np.max(z, axis=1)
    df['score_z_mean'] = np.mean(z, axis=1)
    df['score_boundary_max'] = np.max(boundary, axis=1)
    df['score_boundary_mean'] = np.mean(boundary, axis=1)

    output_csv = Path(args.output_csv)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_csv, index=False)

    summary = {
        'rcs_dir': str(rcs_dir),
        'output_csv': str(output_csv),
        'num_models': int(len(df)),
        'num_benign': int(np.sum(df['label'] == 0)),
        'num_poisoned': int(np.sum(df['label'] == 1)),
        'auroc': {},
    }
    for score_name in ['score_z_max', 'score_z_mean', 'score_boundary_max', 'score_boundary_mean']:
        auc = rank_auc(df['label'].to_numpy(), df[score_name].to_numpy())
        summary['auroc'][score_name] = None if auc is None else float(auc)

    summary_json = Path(args.summary_json) if args.summary_json else output_csv.with_suffix('.summary.json')
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True))
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
