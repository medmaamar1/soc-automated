import warnings
import tempfile
def clean_csv_header(input_csv):
    """Read the CSV, clean the header, and write to a temp file. Return temp file path and cleaned header list."""
    with open(input_csv, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    # Clean header
    header = lines[0].strip().split(',')
    cleaned_header = [normalize_colname(c) for c in header]
    # Write cleaned header and rest of file to temp file
    temp = tempfile.NamedTemporaryFile(delete=False, mode='w', encoding='utf-8', newline='')
    temp.write(','.join(cleaned_header) + '\n')
    temp.writelines(lines[1:])
    temp.close()
    return temp.name, cleaned_header
"""
Rare-Attack-Aware Outlier Audit Script

- Scans numeric columns for outliers (e.g., >99.9th percentile or <0.1st percentile)
- Checks if outlier values co-occur with rare attack labels
- Reports which features have outliers linked to rare attacks (do NOT modify data)
- Outputs a CSV/MD report for review
"""

import os
import pandas as pd
import numpy as np
import argparse
import re

CHUNKSIZE = 200000
RARITY_REPORT = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'column_rarity_report.csv')
RARE_ATTACKS_CSV = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'rare_attack_labels.csv')
INPUT_CSV = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'combined_MachineLearningCVE.csv')
REPORT_CSV = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'outlier_rare_attack_audit.csv')


def get_rare_attacks(rare_attacks_csv):
    df = pd.read_csv(rare_attacks_csv)
    return set(df[df['Rare'] == True]['Label'].astype(str))


def normalize_colname(name):
    # Remove BOMs, whitespace, punctuation, lowercase, and hidden chars
    s = str(name)
    s = s.encode('utf-8').decode('utf-8-sig')  # Remove BOM if present
    s = s.replace("\ufeff", "").replace("\ufffd", " ")
    s = s.strip().lower()
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"[,;:\(\)\[\]\/\\]+", " ", s)
    s = s.replace(" .", ".")
    s = s.strip()
    return s

def get_numeric_columns(rarity_report):
    df = pd.read_csv(rarity_report)
    # Exclude Label and columns with very few unique values (likely categorical)
    return [str(row['Column']).strip() for _, row in df.iterrows() if row['Unique Values'] > 10 and normalize_colname(row['Column']) != 'label']


def audit_outliers(input_csv, numeric_cols, rare_attacks, report_csv, quantile=0.999):
    # Suppress numpy RuntimeWarnings for invalid values
    warnings.filterwarnings('ignore', category=RuntimeWarning)
    # Clean the CSV header and use the cleaned temp file for all processing
    cleaned_csv, cleaned_header = clean_csv_header(input_csv)
    header_map = {c: c for c in cleaned_header}
    # For debugging, print header_map if a column is not found
    # Compute outlier thresholds
    stats = {col: {'high': None, 'low': None} for col in numeric_cols}
    # First pass: get quantiles
    for col in numeric_cols:
        norm_col = normalize_colname(col)
        actual_col = header_map.get(norm_col, norm_col)
        if not actual_col:
            print(f"Warning: Could not find column '{col}' in cleaned CSV header. Available columns: {list(header_map.values())}")
            continue
        values = []
        try:
            for chunk in pd.read_csv(cleaned_csv, usecols=[actual_col], chunksize=CHUNKSIZE):
                chunk_vals = pd.to_numeric(chunk[actual_col], errors='coerce')
                chunk_vals = chunk_vals[np.isfinite(chunk_vals)]  # filter out NaN/inf
                values.extend(chunk_vals.tolist())
        except Exception as e:
            print(f"Error reading column '{actual_col}': {e}")
            continue
        if values:
            arr = np.array(values)
            arr = arr[np.isfinite(arr)]  # filter out NaN/inf again just in case
            if arr.size > 0:
                stats[col]['high'] = np.nanpercentile(arr, quantile*100)
                stats[col]['low'] = np.nanpercentile(arr, (1-quantile)*100)
    # Second pass: check if outliers co-occur with rare attacks
    results = []
    for col in numeric_cols:
        norm_col = normalize_colname(col)
        actual_col = header_map.get(norm_col, norm_col)
        if not actual_col:
            continue
        high = stats[col]['high']
        low = stats[col]['low']
        if high is None:
            continue
        # Find label column
        label_col = 'label'  # always normalized in cleaned header
        rare_attack_found = False
        try:
            for chunk in pd.read_csv(cleaned_csv, usecols=[actual_col, label_col], chunksize=CHUNKSIZE):
                chunk_num = pd.to_numeric(chunk[actual_col], errors='coerce')
                mask = (chunk_num >= high) | (chunk_num <= low)
                if mask.any():
                    rare_labels = set(chunk.loc[mask, label_col].astype(str))
                    if rare_labels & rare_attacks:
                        rare_attack_found = True
                        break
        except Exception as e:
            print(f"Error reading columns '{actual_col}', '{label_col}': {e}")
            continue
        results.append({'Column': col, 'High Outlier': high, 'Low Outlier': low, 'Rare Attack Outlier': rare_attack_found})
    pd.DataFrame(results).to_csv(report_csv, index=False)
    print('Audit complete. Report:', report_csv)


def main():
    parser = argparse.ArgumentParser(description='Audit outliers for rare attack association.')
    parser.add_argument('--input', default=INPUT_CSV, help='Input CSV file')
    parser.add_argument('--rarity', default=RARITY_REPORT, help='Column rarity report CSV')
    parser.add_argument('--rare-attacks', default=RARE_ATTACKS_CSV, help='Rare attack labels CSV')
    parser.add_argument('--report', default=REPORT_CSV, help='Output report CSV')
    parser.add_argument('--quantile', type=float, default=0.999, help='Quantile for outlier threshold (default 0.999)')
    args = parser.parse_args()

    rare_attacks = get_rare_attacks(args.rare_attacks)
    numeric_cols = get_numeric_columns(args.rarity)
    audit_outliers(args.input, numeric_cols, rare_attacks, args.report, args.quantile)

if __name__ == '__main__':
    main()
