
import os
import pandas as pd
import numpy as np
import argparse

SAMPLE_ROWS = 200000
CHUNKSIZE = 200000
THRESHOLD = 0.95

def sample_dataframe(path, nrows=SAMPLE_ROWS, chunksize=CHUNKSIZE):
    samples = []
    total = 0
    for chunk in pd.read_csv(path, chunksize=chunksize):
        if total >= nrows:
            break
        take = min(nrows - total, len(chunk))
        if take == len(chunk):
            samples.append(chunk)
        else:
            samples.append(chunk.sample(n=take, random_state=42))
        total += take
    if not samples:
        return pd.read_csv(path, nrows=nrows)
    return pd.concat(samples, ignore_index=True)

def pick_drops_from_corr(corr_abs, cols, thresh=THRESHOLD):
    # corr_abs: DataFrame of absolute correlations
    # strategy: for each correlated pair (i,j) with i<j and corr>=thresh,
    # drop the column with higher mean absolute correlation
    drop_set = set()
    # compute mean abs corr per column
    mean_abs = corr_abs.mean()
    n = len(cols)
    for i in range(n):
        for j in range(i+1, n):
            if corr_abs.iat[i, j] >= thresh:
                ci = cols[i]
                cj = cols[j]
                # if already scheduled to drop, skip
                if ci in drop_set or cj in drop_set:
                    continue
                # drop the one with higher mean abs corr
                if mean_abs[ci] >= mean_abs[cj]:
                    drop_set.add(ci)
                else:
                    drop_set.add(cj)
    return sorted(drop_set)

def main():

    parser = argparse.ArgumentParser(description='Drop highly correlated columns from CSV.')
    parser.add_argument('--input', required=True, help='Input CSV file')
    parser.add_argument('--output', required=True, help='Output reduced CSV file')
    parser.add_argument('--dropped', default='dropped_columns.txt', help='Output dropped columns log')
    parser.add_argument('--kept', default='kept_columns.csv', help='Output kept columns log')
    parser.add_argument('--sample-rows', type=int, default=SAMPLE_ROWS, help='Rows to sample for correlation calculation')
    parser.add_argument('--chunksize', type=int, default=CHUNKSIZE, help='Chunk size for streaming')
    parser.add_argument('--threshold', type=float, default=THRESHOLD, help='Correlation threshold for dropping')
    parser.add_argument('--inplace', action='store_true', help='Overwrite input file in-place (atomic)')
    parser.add_argument('--final', action='store_true', help='Write output to final cleaned CSV (combined_MachineLearningCVE_final.csv)')
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print('Input file not found at', args.input)
        return

    print('Sampling for correlation calculation...')
    sample = sample_dataframe(args.input, args.sample_rows, args.chunksize)
    print('Sample shape:', sample.shape)

    # identify label column (assume last)
    all_cols = list(sample.columns)
    label_col = all_cols[-1]

    # numeric features only (exclude label)
    num = sample.select_dtypes(include=[np.number]).copy()
    if label_col in num.columns:
        num = num.drop(columns=[label_col])

    if num.shape[1] == 0:
        print('No numeric features found to evaluate correlation.')
        return

    print('Computing absolute correlation matrix for', num.shape[1], 'numeric features')
    corr = num.corr()
    corr_abs = corr.abs()
    cols = list(corr_abs.columns)

    drops = pick_drops_from_corr(corr_abs, cols, args.threshold)
    print('Identified', len(drops), 'columns to drop with |corr| >=', args.threshold)

    kept = [c for c in all_cols if c not in drops]

    # Stream through input CSV and write reduced CSV
    first_write = True
    total_rows = 0
    # determine output path and tmp file for atomic replace (support --final)
    if args.final:
        output_path = os.path.join('02_SIEM_Install', 'data', 'MachineLearningCVE', 'combined_MachineLearningCVE_final.csv')
    else:
        output_path = args.input if args.inplace else args.output
    tmp_output = output_path + '.tmp'

    print('Streaming full CSV to create reduced file at', output_path)
    for chunk in pd.read_csv(args.input, chunksize=args.chunksize):
        # drop columns that exist in chunk
        to_drop = [c for c in drops if c in chunk.columns]
        reduced = chunk.drop(columns=to_drop)
        if first_write:
            reduced.to_csv(tmp_output, index=False, mode='w', encoding='utf-8')
            first_write = False
        else:
            reduced.to_csv(tmp_output, index=False, header=False, mode='a', encoding='utf-8')
        total_rows += len(reduced)

    # atomic replace to final output
    os.replace(tmp_output, output_path)
    print('Wrote reduced CSV with approx rows:', total_rows)
    print('Wrote reduced CSV with approx rows:', total_rows)

if __name__ == '__main__':
    main()
