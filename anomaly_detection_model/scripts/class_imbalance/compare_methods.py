import pandas as pd
import numpy as np
from collections import Counter
from sklearn.model_selection import train_test_split
from sklearn.utils import resample
from sklearn.metrics import classification_report, f1_score, recall_score
import random
import os

INPUT = r"02_SIEM_Install/data/splits/train_stratified.csv"
LOG = r"02_SIEM_Install/data/logs/class_imbalance_methods.log"
SEED = 42
random.seed(SEED)
np.random.seed(SEED)

# 1. Analyze class distribution
chunks = []
for chunk in pd.read_csv(INPUT, chunksize=200000):
    chunks.append(chunk)
data = pd.concat(chunks, ignore_index=True)
class_counts = Counter(data['Label'])

with open(LOG, 'w') as logf:
    logf.write(f"Random seed: {SEED}\n")
    logf.write("Original class distribution:\n")
    for k, v in class_counts.items():
        logf.write(f"{k}: {v}\n")

    # 2. Oversampling (random)
    majority = data[data['Label'] == class_counts.most_common(1)[0][0]]
    minorities = [data[data['Label'] == label] for label in class_counts if label != class_counts.most_common(1)[0][0]]
    max_count = class_counts.most_common(1)[0][1]
    oversampled = [majority]
    for group in minorities:
        oversampled.append(resample(group, replace=True, n_samples=max_count, random_state=SEED))
    oversampled_data = pd.concat(oversampled, ignore_index=True)
    oversampled_counts = Counter(oversampled_data['Label'])

    logf.write("\nOversampled class distribution:\n")
    for k, v in oversampled_counts.items():
        logf.write(f"{k}: {v}\n")

    # 3. Undersampling (random)
    min_count = min(class_counts.values())
    undersampled = [resample(data[data['Label'] == label], replace=False, n_samples=min_count, random_state=SEED) for label in class_counts]
    undersampled_data = pd.concat(undersampled, ignore_index=True)
    undersampled_counts = Counter(undersampled_data['Label'])

    logf.write("\nUndersampled class distribution:\n")
    for k, v in undersampled_counts.items():
        logf.write(f"{k}: {v}\n")

    # 4. Class weighting (for model training)
    class_weights = {label: max_count/count for label, count in class_counts.items()}
    logf.write("\nClass weights:\n")
    for k, v in class_weights.items():
        logf.write(f"{k}: {v:.2f}\n")

    # 5. Evaluation metrics (dummy classifier for demonstration)
    from sklearn.dummy import DummyClassifier
    X = data.drop(columns=['Label'])
    y = data['Label']
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=SEED, stratify=y)

    # Dummy classifier for baseline
    dummy = DummyClassifier(strategy='most_frequent', random_state=SEED)
    dummy.fit(X_train, y_train)
    preds = dummy.predict(X_val)
    report = classification_report(y_val, preds, output_dict=True)

    logf.write("\nDummy classifier metrics (baseline):\n")
    for label in class_counts:
        f1 = report.get(label, {}).get('f1-score', 0)
        recall = report.get(label, {}).get('recall', 0)
        logf.write(f"{label}: F1={f1:.3f}, Recall={recall:.3f}\n")

    logf.write("\nNote: Replace dummy classifier with your actual model for real evaluation.\n")

print("Class imbalance methods compared. See log for details.")

# Optionally, visualize class distributions (add plots to README if needed)
try:
    import matplotlib.pyplot as plt
    plt.figure(figsize=(10,6))
    plt.bar(class_counts.keys(), class_counts.values())
    plt.title('Original Class Distribution')
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.savefig('02_SIEM_Install/scripts/class_imbalance/original_distribution.png')
    plt.close()
    plt.figure(figsize=(10,6))
    plt.bar(oversampled_counts.keys(), oversampled_counts.values())
    plt.title('Oversampled Class Distribution')
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.savefig('02_SIEM_Install/scripts/class_imbalance/oversampled_distribution.png')
    plt.close()
    plt.figure(figsize=(10,6))
    plt.bar(undersampled_counts.keys(), undersampled_counts.values())
    plt.title('Undersampled Class Distribution')
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.savefig('02_SIEM_Install/scripts/class_imbalance/undersampled_distribution.png')
    plt.close()
except Exception as e:
    print("Visualization failed:", e)
