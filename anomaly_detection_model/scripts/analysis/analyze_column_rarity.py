"""
Analyze Column Rarity Script

- Scans large CSV in chunks for column value distributions
- Reports unique values, most/least common values, rare value flags (<0.1%), constant/near-constant columns
- Outputs summary CSV and recommendations
"""
import os
import pandas as pd
import argparse
from collections import Counter, defaultdict

CHUNKSIZE = 200000


def analyze_column_rarity(input_path, output_path, rare_threshold=0.001, near_constant_threshold=0.999):
    value_counts = defaultdict(Counter)
    total_counts = defaultdict(int)

    # Scan in chunks
    for chunk in pd.read_csv(input_path, chunksize=CHUNKSIZE):
        for col in chunk.columns:
            total_counts[col] += chunk[col].shape[0]
            value_counts[col].update(chunk[col].astype(str))

    rows = []
    recommendations = []
    for col in value_counts:
        vc = value_counts[col]
        total = total_counts[col]
        unique = len(vc)
        most_common, most_freq = vc.most_common(1)[0]
        least_common, least_freq = vc.most_common()[-1]
        most_pct = most_freq / total if total else 0
        least_pct = least_freq / total if total else 0
        rare_flag = least_pct < rare_threshold
        near_constant_flag = most_pct > near_constant_threshold
        constant_flag = unique == 1
        rows.append({
            'Column': col,
            'Unique Values': unique,
            'Most Common': most_common,
            'Most Freq': most_freq,
            'Most %': f'{most_pct:.4f}',
            'Least Common': least_common,
            'Least Freq': least_freq,
            'Least %': f'{least_pct:.4f}',
            'Constant': constant_flag,
            'Near-Constant': near_constant_flag,
            'Rare Value Flag': rare_flag,
        })
        if constant_flag:
            recommendations.append(f"Drop '{col}': constant value '{most_common}'")
        elif near_constant_flag and rare_flag:
            recommendations.append(f"Review '{col}': near-constant but rare value '{least_common}' ({least_pct*100:.2f}%) may indicate attack signal")
        elif near_constant_flag:
            recommendations.append(f"Drop '{col}': near-constant (>99.9%)")
    pd.DataFrame(rows).to_csv(output_path, index=False)
    print('Analysis complete. Output:', output_path)
    print('Recommendations:')
    for rec in recommendations:
        print(rec)


def main():
    parser = argparse.ArgumentParser(description='Analyze column rarity in large CSV.')
    parser.add_argument('--input', required=True, help='Input CSV file')
    parser.add_argument('--output', default='column_rarity_report.csv', help='Output report CSV')
    parser.add_argument('--rare-threshold', type=float, default=0.001, help='Rare value threshold (default 0.1%)')
    parser.add_argument('--near-constant-threshold', type=float, default=0.999, help='Near-constant threshold (default 99.9%)')
    args = parser.parse_args()
    analyze_column_rarity(args.input, args.output, args.rare_threshold, args.near_constant_threshold)


if __name__ == '__main__':
    main()
