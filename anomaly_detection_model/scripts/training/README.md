# Training Module — Random Forest Classifier

## Overview
Trains a Random Forest classifier on the cleaned, stratified IDS dataset.
Class imbalance is handled via **SMOTE** (Synthetic Minority Over-sampling Technique)
applied exclusively to the training split.

## Inputs
| File | Description |
|------|-------------|
| `data/splits/train_stratified.csv` | 80% stratified training split |
| `data/splits/test_stratified.csv`  | 20% stratified test split    |

## Outputs (written to `data/training/`)
| File | Description |
|------|-------------|
| `rf_model.pkl`               | Serialized trained model (pickle) |
| `classification_report.txt`  | Per-class precision / recall / F1 |
| `label_map.csv`              | Integer ↔ original label mapping  |

## Usage
```bash
# Default run (200 trees, all CPU cores)
py train_random_forest.py

# Custom run
py train_random_forest.py --n-estimators 300 --max-depth 30 --smote-k 3
```

## Arguments
| Argument | Default | Description |
|----------|---------|-------------|
| `--n-estimators` | 200 | Number of decision trees |
| `--max-depth` | None | Max depth per tree (None = unlimited) |
| `--n-jobs` | -1 | CPU cores (-1 = all available) |
| `--smote-k` | 5 | SMOTE k_neighbors parameter |

## Dependencies
```
scikit-learn
imbalanced-learn
pandas
numpy
```
Install via: `pip install scikit-learn imbalanced-learn pandas numpy`
