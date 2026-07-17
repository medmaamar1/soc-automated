import pandas as pd, numpy as np, seaborn as sns, matplotlib.pyplot as plt
import glob, os

infile = r"02_SIEM_Install/data/combined_flows.csv"
out_dir = r"02_SIEM_Install/data"
sample_rows = 200000

print('Loading sample (up to', sample_rows, 'rows) from', infile)
df = pd.read_csv(infile, nrows=sample_rows, low_memory=False)
num = df.select_dtypes(include=[np.number])
print('Numeric columns count:', num.shape[1])
num = num.dropna(axis=1, how='all')
# drop columns with constant values
num = num.loc[:, num.nunique(dropna=True) > 1]
print('Numeric columns after dropping constants:', num.shape[1])

# compute Pearson
print('Computing Pearson correlation...')
pear = num.corr(method='pearson')
pear.to_csv(os.path.join(out_dir, 'corr_pearson.csv'))
print('Saved corr_pearson.csv')

# compute Spearman
print('Computing Spearman correlation...')
spear = num.corr(method='spearman')
spear.to_csv(os.path.join(out_dir, 'corr_spearman.csv'))
print('Saved corr_spearman.csv')

# extract top absolute correlations (upper triangle, exclude self)
print('Extracting top correlated pairs...')
abs_pear = pear.abs()
cols = abs_pear.columns.tolist()
rows = []
for i in range(len(cols)):
    for j in range(i+1, len(cols)):
        a = cols[i]; b = cols[j]
        val = abs_pear.iloc[i,j]
        rows.append((a,b,val, pear.iloc[i,j], spear.iloc[i,j] if 'spear' in globals() else None))

pairs = pd.DataFrame(rows, columns=['col1','col2','abs_pearson','pearson','spearman'])
# sort by abs_pearson desc
pairs = pairs.sort_values('abs_pearson', ascending=False)

pairs.to_csv(os.path.join(out_dir, 'top_correlations.csv'), index=False)
print('Saved top_correlations.csv')

# save top 50
pairs.head(50).to_csv(os.path.join(out_dir, 'top_correlations_head50.csv'), index=False)

# heatmap for top N columns by variance to keep image readable
var_sorted = num.var().sort_values(ascending=False)
topn = list(var_sorted.head(30).index)
mat = num[topn].corr()
plt.figure(figsize=(14,12))
sns.heatmap(mat, annot=False, cmap='vlag', center=0)
plt.title('Correlation heatmap (top 30 by variance)')
plt.tight_layout()
plt.savefig(os.path.join(out_dir, 'corr_heatmap_top30.png'))
print('Saved heatmap corr_heatmap_top30.png')

print('Done')