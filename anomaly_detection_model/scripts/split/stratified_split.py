import pandas as pd
import os
from collections import Counter

INPUT = r"C:\Users\Bvmt2025\Desktop\tools\Soc Automated\02_SIEM_Install\data\MachineLearningCVE\combined_MachineLearningCVE_working.csv"
TRAIN_OUT = r"C:\Users\Bvmt2025\Desktop\tools\Soc Automated\02_SIEM_Install\data\splits\train_stratified.csv"
TEST_OUT = r"C:\Users\Bvmt2025\Desktop\tools\Soc Automated\02_SIEM_Install\data\splits\test_stratified.csv"
CHUNKSIZE = 200000
SPLIT_RATIO = 0.8

# Check for Label column
label_found = False
for chunk in pd.read_csv(INPUT, chunksize=CHUNKSIZE):
    if 'Label' in chunk.columns:
        label_found = True
        break
if not label_found:
    print("ERROR: 'Label' column not found.")
    exit(1)

# Read all data in chunks and concatenate
chunks = []
for chunk in pd.read_csv(INPUT, chunksize=CHUNKSIZE):
    chunks.append(chunk)
data = pd.concat(chunks, ignore_index=True)

# Stratified split
train = []
test = []
for label, group in data.groupby('Label'):
    n = len(group)
    n_train = int(n * SPLIT_RATIO)
    train.append(group.iloc[:n_train])
    test.append(group.iloc[n_train:])
train_df = pd.concat(train, ignore_index=True)
test_df = pd.concat(test, ignore_index=True)

train_df.to_csv(TRAIN_OUT, index=False)
test_df.to_csv(TEST_OUT, index=False)

print("Stratified split complete. Outputs saved in data/splits.")