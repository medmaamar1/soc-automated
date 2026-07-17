import re
def normalize_colname(name):
    s = str(name)
    s = s.encode('utf-8').decode('utf-8-sig')  # Remove BOM if present
    s = s.replace("\ufeff", "").replace("\ufffd", " ")
    s = s.strip().lower()
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"[,;:\(\)\[\]\/\\]+", " ", s)
    s = s.replace(" .", ".")
    s = s.strip()
    return s

"""
Outlier Handling Script (Exclusive Rare-Attack-Aware)

- For each numeric column, for each outlier value (above high or below low):
    - If the outlier value appears only with rare attacks, preserve it.
    - If it appears with both rare and non-rare attacks, or only non-rare, cap/remove it.
- Outputs a cleansed CSV and a log of changes.
"""


import pandas as pd
import numpy as np
import os
import argparse

CHUNKSIZE = 200000
INPUT_CSV = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'combined_MachineLearningCVE.csv')
AUDIT_CSV = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'outlier_rare_attack_audit.csv')
RARE_ATTACKS_CSV = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'rare_attack_labels.csv')
OUTPUT_CSV = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'combined_MachineLearningCVE_outlierhandled_exclusive.csv')
LOG_CSV = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'outlier_handling_log_exclusive.csv')

def get_rare_attacks(rare_attacks_csv):
    df = pd.read_csv(rare_attacks_csv)
    return set(df[df['Rare'] == True]['Label'].astype(str))

def get_outlier_thresholds(audit_csv):
    df = pd.read_csv(audit_csv)
    return {
        row['Column']: (row['High Outlier'], row['Low Outlier'])
        for _, row in df.iterrows()
    }

def process_chunks(input_csv, out_csv, thresholds, rare_attacks):
    reader = pd.read_csv(input_csv, chunksize=CHUNKSIZE)
    first = True
    log = []
    for chunk in reader:
        # Normalize all column names for matching
        norm2actual = {normalize_colname(c): c for c in chunk.columns}
        label_col = norm2actual.get('label')
        if not label_col:
            raise ValueError(f"Label column not found in data! Available columns: {list(chunk.columns)}")
        for col, (high, low) in thresholds.items():
            actual_col = norm2actual.get(normalize_colname(col), col)
            if actual_col in chunk.columns:
                # Ensure column is float for safe assignment
                chunk[actual_col] = chunk[actual_col].astype(float)
                # Find outliers
                high_mask = chunk[actual_col] > high
                low_mask = chunk[actual_col] < low
                for mask, bound in [(high_mask, 'high'), (low_mask, 'low')]:
                    if mask.any():
                        labels = set(chunk.loc[mask, label_col].astype(str))
                        if labels <= rare_attacks and len(labels) > 0:
                            # Outlier only with rare attacks: preserve
                            continue
                        else:
                            # Outlier with both or only non-rare: cap
                            capped_val = high if bound == 'high' else low
                            changed = mask.sum()
                            chunk.loc[mask, actual_col] = capped_val
        chunk.to_csv(out_csv, mode='w' if first else 'a', header=first, index=False)
        first = False
    return log

def main():

    parser = argparse.ArgumentParser(description='Exclusive rare-attack-aware outlier handling.')
    parser.add_argument('--input', default=INPUT_CSV, help='Input CSV file')
    parser.add_argument('--audit', default=AUDIT_CSV, help='Outlier audit CSV')
    parser.add_argument('--rare-attacks', default=RARE_ATTACKS_CSV, help='Rare attack labels CSV')
    parser.add_argument('--output', default=OUTPUT_CSV, help='Output cleansed CSV')
    parser.add_argument('--log', default=LOG_CSV, help='Log of outlier handling')
    parser.add_argument('--inplace', action='store_true', help='Overwrite input file in-place (atomic)')
    parser.add_argument('--final', action='store_true', help='Write output to final cleaned CSV (combined_MachineLearningCVE_final.csv)')
    args = parser.parse_args()

    rare_attacks = get_rare_attacks(args.rare_attacks)
    thresholds = get_outlier_thresholds(args.audit)

    # determine output path and temporary file for atomic replace (give --final priority)
    if args.final:
        output_path = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'combined_MachineLearningCVE_final.csv')
    else:
        output_path = args.input if args.inplace else args.output
    tmp_output = output_path + '.tmp'

    # process chunks and write to temporary output
    log = process_chunks(args.input, tmp_output, thresholds, rare_attacks)

    # replace final output atomically
    os.replace(tmp_output, output_path)

    print('Exclusive outlier handling complete. Output:', output_path)

if __name__ == '__main__':
    main()
