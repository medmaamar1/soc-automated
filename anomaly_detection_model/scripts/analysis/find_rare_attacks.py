"""
Script to Identify Rare Attack Labels

- Scans the Label column in the main CSV
- Reports all unique attack labels and their frequencies
- Flags rare attacks (e.g., <0.1% of total rows)
- Outputs a list of rare attack labels for hard-coding in feature selection scripts
"""
import os
import pandas as pd
import argparse

CHUNKSIZE = 200000

def find_rare_attacks(input_path, output_path, rare_threshold=0.001):
    # Read header and auto-detect label column (case/whitespace-insensitive)
    with open(input_path, 'r', encoding='utf-8') as f:
        header = f.readline().strip().split(',')
    header_clean = [h.strip().lower() for h in header]
    label_candidates = ['label', 'labels', 'attack_label']
    label_col = None
    for candidate in label_candidates:
        if candidate in header_clean:
            label_col = header[header_clean.index(candidate)]
            break
    if not label_col:
        raise ValueError(f"Could not find label column in CSV header. Candidates tried: {label_candidates}")

    label_counts = {}
    total = 0
    for chunk in pd.read_csv(input_path, usecols=[label_col], chunksize=CHUNKSIZE):
        for label, count in chunk[label_col].value_counts().items():
            label_counts[label] = label_counts.get(label, 0) + count
        total += chunk.shape[0]
    rows = []
    rare_attacks = []
    for label, count in sorted(label_counts.items(), key=lambda x: x[1]):
        pct = count / total if total else 0
        is_rare = pct < rare_threshold
        rows.append({'Label': label, 'Count': count, 'Percent': f'{pct:.6f}', 'Rare': is_rare})
        if is_rare:
            rare_attacks.append(label)
    pd.DataFrame(rows).to_csv(output_path, index=False)
    print('Detected label column:', label_col)
    print('Rare attacks:', rare_attacks)
    print('Output:', output_path)
    return rare_attacks

def main():
    parser = argparse.ArgumentParser(description='Find rare attack labels in the dataset.')
    parser.add_argument('--input', required=True, help='Input CSV file')
    parser.add_argument('--output', default='rare_attack_labels.csv', help='Output CSV')
    parser.add_argument('--rare-threshold', type=float, default=0.001, help='Rare attack threshold (default 0.1%)')
    args = parser.parse_args()
    find_rare_attacks(args.input, args.output, args.rare_threshold)

if __name__ == '__main__':
    main()
