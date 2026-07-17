import pandas as pd
from imblearn.over_sampling import SMOTE
from collections import Counter
import numpy as np
import random

INPUT = r"02_SIEM_Install/data/splits/train_stratified.csv"
OUTPUT = r"02_SIEM_Install/data/splits/train_smote.csv"
LOG = r"02_SIEM_Install/data/logs/smote_implementation.log"
SEED = 42
random.seed(SEED)
np.random.seed(SEED)

# Read data
chunks = []
for chunk in pd.read_csv(INPUT, chunksize=200000):
    chunks.append(chunk)
data = pd.concat(chunks, ignore_index=True)

# Separate features and labels
X = data.drop(columns=['Label'])
y = data['Label']

# Apply SMOTE
smote = SMOTE(random_state=SEED)
X_res, y_res = smote.fit_resample(X, y)

# Combine back to DataFrame
resampled_data = pd.DataFrame(X_res, columns=X.columns)
resampled_data['Label'] = y_res
resampled_data.to_csv(OUTPUT, index=False)

# Log class distribution
with open(LOG, 'w') as logf:
    logf.write("SMOTE applied.\n")
    logf.write(f"Random seed: {SEED}\n")
    logf.write("Resampled class distribution:\n")
    for k, v in Counter(y_res).items():
        logf.write(f"{k}: {v}\n")
print("SMOTE implementation complete. Output and log saved.")