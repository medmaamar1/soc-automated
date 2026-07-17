import zipfile, os, glob, pandas as pd
zip_path = r"GeneratedLabelledFlows (1).zip"
dest = r"02_SIEM_Install/data/TrafficLabelling"
if not os.path.exists(zip_path):
    print('ZIP not found at', zip_path)
else:
    os.makedirs(dest, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        for member in z.namelist():
            name = member.strip()
            name = name.replace(' /', '/')
            name = name.replace('\\', '/')
            if name.startswith('/'):
                name = name[1:]
            if not name or name.endswith('/'):
                continue
            target = os.path.join(dest, name)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with z.open(member) as src, open(target, 'wb') as dst:
                dst.write(src.read())
    print('ZIP extracted to', dest)

# combine CSVs
out_combined = r"02_SIEM_Install/data/combined_flows.csv"
out_binary = r"02_SIEM_Install/data/combined_flows_binary.csv"
files = sorted(glob.glob(os.path.join(dest, '**', '*.csv'), recursive=True))
if not files:
    print('No CSV files found in', dest)
    raise SystemExit(1)
print('Found', len(files), 'CSV files')
first = True
for f in files:
    print('Processing', f)
    for chunk in pd.read_csv(f, chunksize=200000):
        if first:
            chunk.to_csv(out_combined, index=False, mode='w')
            first = False
        else:
            chunk.to_csv(out_combined, index=False, header=False, mode='a')
print('Combined saved to', out_combined)
# create binary label file
first = True
for chunk in pd.read_csv(out_combined, chunksize=200000):
    chunk['binary_label'] = chunk['Label'].apply(lambda x: 'BENIGN' if str(x).strip().upper()=='BENIGN' else 'MALICIOUS')
    if first:
        chunk.to_csv(out_binary, index=False, mode='w')
        first=False
    else:
        chunk.to_csv(out_binary, index=False, header=False, mode='a')
print('Binary-labeled saved to', out_binary)
# print label counts (combined)
from collections import Counter
cnt = Counter()
for chunk in pd.read_csv(out_combined, usecols=['Label'], chunksize=200000):
    cnt.update(chunk['Label'].astype(str).str.strip().tolist())
print('Label distribution (combined):')
for k,v in cnt.most_common():
    print(k, v)
# print binary counts
cnt2 = Counter()
for chunk in pd.read_csv(out_binary, usecols=['binary_label'], chunksize=200000):
    cnt2.update(chunk['binary_label'].astype(str).str.strip().tolist())
print('Binary distribution:')
for k,v in cnt2.most_common():
    print(k, v)
