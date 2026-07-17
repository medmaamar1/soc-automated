import pandas as pd
import os

path = os.path.join('02_SIEM_Install', 'data', 'combined_MachineLearningCVE.csv')
if not os.path.exists(path):
    print('Combined file not found at', path)
    raise SystemExit(1)

label_counts = {}
# determine last column name from header
hdr = pd.read_csv(path, nrows=0)
last_col = hdr.columns[-1]
for chunk in pd.read_csv(path, usecols=[last_col], chunksize=200000):
    vc = chunk[last_col].astype(str).str.strip().value_counts()
    for k,v in vc.items():
        label_counts[k] = label_counts.get(k,0) + int(v)

print('Top labels in combined file:')
for k,v in sorted(label_counts.items(), key=lambda x:-x[1])[:50]:
    print(k, ':', v)
