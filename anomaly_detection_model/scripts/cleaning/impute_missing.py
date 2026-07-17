"""
Impute Missing Values Script

- Replaces NaN/inf in specified columns with 0, leaves N/A columns untouched.
- Input: header-normalized CSV (path configurable)
- Output: imputed CSV and report CSV/MD

Column groups and rules are based on the provided table.
"""
import os
import pandas as pd
import numpy as np
import argparse

# Columns to impute with 0
IMPUTE_ZERO = [
    # Rate Features
    'Flow Bytes/s', 'Flow Packets/s', 'Fwd Packets/s', 'Bwd Packets/s',
    'Flow Bytes s', 'Flow Packets s', 'Fwd Packets s', 'Bwd Packets s',
    # Std/Variance
    'Fwd Packet Length Std', 'Bwd Packet Length Std', 'Flow IAT Std', 'Packet Length Std', 'Packet Length Variance', 'Active Std', 'Idle Std',
    # IAT Stats
    'Flow IAT Mean', 'Flow IAT Std', 'Flow IAT Max', 'Flow IAT Min',
    'Fwd IAT Mean', 'Fwd IAT Std', 'Fwd IAT Max', 'Fwd IAT Min',
    'Bwd IAT Mean', 'Bwd IAT Std', 'Bwd IAT Max', 'Bwd IAT Min',
    # Min/Max/Mean Length
    'Fwd Packet Length Min', 'Fwd Packet Length Max', 'Fwd Packet Length Mean',
    'Bwd Packet Length Min', 'Bwd Packet Length Max', 'Bwd Packet Length Mean',
    'Min Packet Length', 'Max Packet Length', 'Packet Length Mean',
    # Bulk/Subflow
    'Fwd Avg Bytes/Bulk', 'Fwd Avg Packets/Bulk', 'Fwd Avg Bulk Rate',
    'Bwd Avg Bytes/Bulk', 'Bwd Avg Packets/Bulk', 'Bwd Avg Bulk Rate',
    'Subflow Fwd Bytes', 'Subflow Bwd Bytes', 'Subflow Fwd Packets', 'Subflow Bwd Packets',
]

# Columns to leave untouched (N/A recommended)
NA_COLUMNS = [
    # Flag Counts and Binary Flags
    'FIN Flag Count', 'SYN Flag Count', 'RST Flag Count', 'PSH Flag Count', 'ACK Flag Count', 'URG Flag Count', 'ECE Flag Count', 'CWE Flag Count',
    'Fwd PSH Flags', 'Bwd PSH Flags', 'Fwd URG Flags', 'Bwd URG Flags',
    # Basic Counts and Totals
    'Total Fwd Packets', 'Total Backward Packets', 'Total Length of Fwd Packets', 'Total Length of Bwd Packets', 'act_data_pkt_fwd',
    # Time Totals
    'Flow Duration', 'Fwd IAT Total', 'Bwd IAT Total', 'Active Mean', 'Active Max', 'Active Min', 'Idle Mean', 'Idle Max', 'Idle Min',
    # Other
    'Destination Port', 'Init_Win_bytes_forward', 'Init_Win_bytes_backward', 'min_seg_size_forward', 'Down/Up Ratio', 'Average Packet Size', 'Fwd Header Length', 'Bwd Header Length', 'Fwd Header Length.1',
]


def impute_chunk(chunk, impute_zero_cols):
    for col in impute_zero_cols:
        if col in chunk.columns:
            chunk[col] = chunk[col].replace([np.nan, np.inf, -np.inf], 0)
            chunk[col] = chunk[col].fillna(0)
    return chunk


def main():
    parser = argparse.ArgumentParser(description='Impute missing values in specified columns.')
    parser.add_argument('--input', default=os.path.join('02_SIEM_Install', 'data', 'preprocessing', 'normalized_headers', 'combined_MachineLearningCVE.csv'), help='Input header-normalized CSV')
    parser.add_argument('--output', default=os.path.join('02_SIEM_Install', 'data', 'preprocessing', 'combined_MachineLearningCVE_imputed.csv'), help='Output imputed CSV')
    parser.add_argument('--inplace', action='store_true', help='Overwrite input file in-place (uses atomic replace)')
    parser.add_argument('--final', action='store_true', help='Write output to final cleaned CSV (combined_MachineLearningCVE_final.csv)')
    parser.add_argument('--report', default=os.path.join('02_SIEM_Install', 'data', 'preprocessing', 'missing_value_report.csv'), help='Output report CSV')
    parser.add_argument('--chunksize', type=int, default=200000)
    args = parser.parse_args()

    input_path = args.input
    # determine output path; preference order: --final -> inplace -> explicit output
    if args.final:
        output_path = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'combined_MachineLearningCVE_final.csv')
    else:
        output_path = args.input if args.inplace else args.output
    tmp_output = output_path + '.tmp'
    report_path = args.report
    chunksize = args.chunksize

    # Track NaN/inf counts per column
    nan_counts = {}
    inf_counts = {}
    total_counts = {}
    first_write = True
    for chunk_idx, chunk in enumerate(pd.read_csv(input_path, chunksize=chunksize)):
        # Drop rows with missing Label (essential for supervised learning)
        if 'Label' in chunk.columns:
            chunk = chunk.dropna(subset=['Label'])

        for col in chunk.columns:
            total_counts[col] = total_counts.get(col, 0) + chunk[col].shape[0]
            nan_count = chunk[col].isna().sum()
            nan_counts[col] = nan_counts.get(col, 0) + nan_count
            inf_count = np.isinf(chunk[col]).sum() if pd.api.types.is_numeric_dtype(chunk[col]) else 0
            inf_counts[col] = inf_counts.get(col, 0) + inf_count
        
        chunk = impute_chunk(chunk, IMPUTE_ZERO)
        
        if first_write:
            chunk.to_csv(tmp_output, index=False, mode='w', encoding='utf-8')
            first_write = False
        else:
            chunk.to_csv(tmp_output, index=False, header=False, mode='a', encoding='utf-8')
    # atomic replace to final path
    os.replace(tmp_output, output_path)
    print(f'Imputation complete. Output: {output_path}')

    print('Imputation complete. Output:', output_path)


if __name__ == '__main__':
    main()
