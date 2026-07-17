import pandas as pd
import os

INPUT = r"02_SIEM_Install/data/MachineLearningCVE/combined_MachineLearningCVE_final.csv"
LOG = r"02_SIEM_Install/data/logs/check_nan.log"
CHUNKSIZE = 200000

nan_found = False
nan_counts = {}
row_count = 0

for chunk in pd.read_csv(INPUT, chunksize=CHUNKSIZE):
    row_count += len(chunk)
    nan_cols = chunk.isna().sum()
    for col, count in nan_cols.items():
        if count > 0:
            nan_found = True
            nan_counts[col] = nan_counts.get(col, 0) + count

with open(LOG, 'w') as logf:
    logf.write(f"Total rows checked: {row_count}\n")
    if nan_found:
        logf.write("NaN values found in the following columns:\n")
        for col, count in nan_counts.items():
            logf.write(f"{col}: {count}\n")
        print("NaN values found. See log for details.")
    else:
        logf.write("No NaN values found.\n")
        print("No NaN values found.")