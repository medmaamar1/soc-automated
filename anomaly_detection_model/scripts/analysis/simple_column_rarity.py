"""
Simple Column Rarity Script

- Scans CSV in chunks for unique value counts per column
- Outputs CSV with column name and number of unique values
"""
import os
import pandas as pd
import argparse
from collections import Counter, defaultdict

CHUNKSIZE = 200000

def simple_column_rarity(input_path, output_path):
    value_counts = defaultdict(set)
    for chunk in pd.read_csv(input_path, chunksize=CHUNKSIZE):
        for col in chunk.columns:
            value_counts[col].update(chunk[col].astype(str))
    rows = []
    for col in value_counts:
        rows.append({'Column': col, 'Unique Values': len(value_counts[col])})
    pd.DataFrame(rows).to_csv(output_path, index=False)
    print('Simple rarity analysis complete. Output:', output_path)

def main():
    parser = argparse.ArgumentParser(description='Simple column rarity analysis.')
    parser.add_argument('--input', required=True, help='Input CSV file')
    parser.add_argument('--output', default='simple_column_rarity.csv', help='Output CSV')
    args = parser.parse_args()
    simple_column_rarity(args.input, args.output)

if __name__ == '__main__':
    main()
