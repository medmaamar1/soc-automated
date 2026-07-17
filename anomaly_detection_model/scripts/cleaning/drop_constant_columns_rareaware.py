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
Drop Constant and Near-Constant Columns Script (Rare Attack Aware)

- Uses rarity report and rare attack labels to drop columns from main CSV
- Drops columns where Constant=True
- Drops columns where Near-Constant=True and rare values do NOT co-occur with rare attacks
- Keeps columns where rare values are associated with rare attacks
- Outputs new CSV and a log of dropped columns
"""
import os
import pandas as pd
import argparse

RARITY_REPORT = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'column_rarity_report.csv')
RARE_ATTACKS_CSV = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'rare_attack_labels.csv')
INPUT_CSV = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'combined_MachineLearningCVE.csv')
OUTPUT_CSV = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'combined_MachineLearningCVE_dropped.csv')
LOG_FILE = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'dropped_columns_log.txt')
CHUNKSIZE = 200000


def get_rare_attacks(rare_attacks_csv):
    df = pd.read_csv(rare_attacks_csv)
    return set(df[df['Rare'] == True]['Label'].astype(str))


def get_drop_columns(rarity_report, rare_attacks, input_csv):
    df = pd.read_csv(rarity_report)
    drop_cols = []
    # Read header from input CSV and build normalized mapping
    with open(input_csv, 'r', encoding='utf-8') as f:
        header = f.readline().strip().split(',')
    norm2actual = {normalize_colname(c): c for c in header}
    label_col = norm2actual.get('label', 'Label')
    # For columns with rare values, check if rare value aligns with rare attack
    for _, row in df.iterrows():
        col = row['Column'].strip()
        norm_col = normalize_colname(col)
        actual_col = norm2actual.get(norm_col, col)
        # Only proceed if both actual_col and label_col exist in header
        if actual_col not in header or label_col not in header:
            print(f"Warning: Column '{actual_col}' or label column '{label_col}' not found in CSV. Skipping.")
            continue
        if row['Constant'] == True:
            drop_cols.append(actual_col)
        elif row['Near-Constant'] == True:
            if row['Rare Value Flag'] == False:
                drop_cols.append(actual_col)
            else:
                rare_val = str(row['Least Common']).strip()
                found = False
                for chunk in pd.read_csv(input_csv, usecols=[actual_col, label_col], chunksize=CHUNKSIZE):
                    mask = (chunk[actual_col].astype(str) == rare_val)
                    if mask.any():
                        rare_labels = set(chunk.loc[mask, label_col].astype(str))
                        if rare_labels & rare_attacks:
                            found = True
                            break
                if not found:
                    drop_cols.append(actual_col)
    return drop_cols


def main():
    parser = argparse.ArgumentParser(description='Drop constant and near-constant columns from CSV, aware of rare attacks.')
    parser.add_argument('--input', default=INPUT_CSV, help='Input CSV file')
    parser.add_argument('--rarity', default=RARITY_REPORT, help='Column rarity report CSV')
    parser.add_argument('--rare-attacks', default=RARE_ATTACKS_CSV, help='Rare attack labels CSV')
    parser.add_argument('--output', default=OUTPUT_CSV, help='Output CSV file')
    parser.add_argument('--inplace', action='store_true', help='Overwrite input file in-place (atomic)')
    parser.add_argument('--final', action='store_true', help='Write output to final cleaned CSV (combined_MachineLearningCVE_final.csv)')
    parser.add_argument('--log', default=LOG_FILE, help='Log file for dropped columns')
    parser.add_argument('--chunksize', type=int, default=CHUNKSIZE)
    args = parser.parse_args()

    rare_attacks = get_rare_attacks(args.rare_attacks)
    drop_cols = get_drop_columns(args.rarity, rare_attacks, args.input)
    # determine output path; --final has priority
    if args.final:
        output_path = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'combined_MachineLearningCVE_final.csv')
    else:
        output_path = args.input if args.inplace else args.output
    tmp_output = output_path + '.tmp'
    first_write = True
    total_rows = 0
    for chunk in pd.read_csv(args.input, chunksize=args.chunksize):
        total_rows += len(chunk)
        chunk = chunk.drop(columns=[col for col in drop_cols if col in chunk.columns])
        if first_write:
            chunk.to_csv(tmp_output, index=False, mode='w', encoding='utf-8')
            first_write = False
        else:
            chunk.to_csv(tmp_output, index=False, header=False, mode='a', encoding='utf-8')
    os.replace(tmp_output, output_path)
    print('Dropped columns:', drop_cols)
    print('Output CSV:', output_path)

if __name__ == '__main__':
    main()
