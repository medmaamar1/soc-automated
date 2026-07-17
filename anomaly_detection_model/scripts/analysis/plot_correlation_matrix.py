import os
import math
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# Paths
COMBINED = os.path.join('02_SIEM_Install', 'data', 'combined_MachineLearningCVE.csv')
OUT_DIR = os.path.join('02_SIEM_Install', 'data', 'preprocessing')
FIG_DIR = os.path.join(OUT_DIR, 'figures')
os.makedirs(FIG_DIR, exist_ok=True)

SAMPLE_ROWS = 200000

def sample_dataframe(path, nrows=SAMPLE_ROWS, chunksize=200000):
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

def main():
    if not os.path.exists(COMBINED):
        print('Combined CSV not found at', COMBINED)
        return

    print('Sampling up to', SAMPLE_ROWS, 'rows from combined CSV...')
    df = sample_dataframe(COMBINED, SAMPLE_ROWS)
    print('Sample shape:', df.shape)

    # select numeric columns
    df_num = df.select_dtypes(include=['number']).copy()
    if df_num.shape[1] == 0:
        print('No numeric columns found to compute correlation')
        return

    print('Numeric columns:', df_num.shape[1])
    corr = df_num.corr()

    corr_csv = os.path.join(OUT_DIR, 'correlation_matrix.csv')
    corr.to_csv(corr_csv)
    print('Saved correlation CSV to', corr_csv)

    # plot heatmap
    cols = corr.shape[0]
    figsize = (max(8, min(24, cols * 0.25)), max(6, min(24, cols * 0.25)))
    plt.figure(figsize=figsize)
    sns.set(font_scale=0.6)
    ax = sns.heatmap(corr, cmap='coolwarm', center=0, xticklabels=True, yticklabels=True)
    plt.title('Feature Correlation Matrix')
    plt.tight_layout()
    out_png = os.path.join(FIG_DIR, 'correlation_matrix.png')
    plt.savefig(out_png, dpi=150)
    plt.close()
    print('Saved correlation heatmap to', out_png)

if __name__ == '__main__':
    main()
