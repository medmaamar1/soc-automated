"""
Random Forest Classifier — Training Pipeline
=============================================
Inputs:
  - data/splits/train_stratified.csv
  - data/splits/test_stratified.csv

Class Imbalance Strategy:
  - SMOTE applied to training data only (never touches test set)

Outputs (written to data/training/):
  - classification_report.txt  : per-class precision/recall/F1
  - label_map.csv              : integer <-> original label mapping
  - rf_model.pkl               : serialized trained model

Usage:
  py train_random_forest.py [--n-estimators 200] [--max-depth None]
"""

import argparse
import os
import sys
import time
import pickle
from collections import Counter

import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
)
from sklearn.preprocessing import LabelEncoder

# ─── Paths ────────────────────────────────────────────────────────────────────
BASE = r"C:\Users\Bvmt2025\Desktop\tools\Soc Automated\02_SIEM_Install"
TRAIN_CSV  = os.path.join(BASE, "data", "splits", "train_stratified.csv")
TEST_CSV   = os.path.join(BASE, "data", "splits", "test_stratified.csv")
OUT_DIR    = os.path.join(BASE, "data", "training")
LABEL_COL  = "Label"
SEED       = 42

# ─── CLI ──────────────────────────────────────────────────────────────────────
def parse_args():
    p = argparse.ArgumentParser(description="Train Random Forest with SMOTE.")
    p.add_argument("--n-estimators", type=int, default=200,
                   help="Number of trees (default: 200)")
    p.add_argument("--max-depth", type=int, default=None,
                   help="Max tree depth (default: unlimited)")
    p.add_argument("--n-jobs", type=int, default=-1,
                   help="CPU cores to use (default: all)")
    p.add_argument("--smote-k", type=int, default=5,
                   help="SMOTE k_neighbors (default: 5)")
    return p.parse_args()

# ─── Helpers ──────────────────────────────────────────────────────────────────
def load_csv(path: str, name: str) -> pd.DataFrame:
    print(f"[load] Reading {name} …", flush=True)
    df = pd.read_csv(path)
    print(f"       {len(df):,} rows × {df.shape[1]} cols", flush=True)
    return df

def encode_labels(train_y, test_y):
    """Fit LabelEncoder on train, apply to both splits."""
    le = LabelEncoder()
    le.fit(train_y)
    return le.transform(train_y), le.transform(test_y), le

def apply_smote(X: np.ndarray, y: np.ndarray, k: int) -> tuple:
    """Apply SMOTE; fall back gracefully if a class has too few samples."""
    dist = Counter(y)
    min_samples = min(dist.values())
    k_eff = min(k, min_samples - 1)
    if k_eff < 1:
        print("[smote] Skipping SMOTE — some classes have only 1 sample.",
              flush=True)
        return X, y
    print(f"[smote] Applying SMOTE (k_neighbors={k_eff}) …", flush=True)
    sm = SMOTE(random_state=SEED, k_neighbors=k_eff)
    X_res, y_res = sm.fit_resample(X, y)
    print(f"[smote] Resampled: {len(y_res):,} rows", flush=True)
    return X_res, y_res

def save_label_map(le: LabelEncoder, out_dir: str):
    path = os.path.join(out_dir, "label_map.csv")
    pd.DataFrame({
        "encoded": range(len(le.classes_)),
        "label":   le.classes_,
    }).to_csv(path, index=False)
    print(f"[save] Label map -> {path}", flush=True)

def save_report(report_str: str, cm: np.ndarray, le: LabelEncoder,
                accuracy: float, out_dir: str):
    path = os.path.join(out_dir, "classification_report.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("=" * 70 + "\n")
        f.write("  RANDOM FOREST — CLASSIFICATION REPORT\n")
        f.write("=" * 70 + "\n\n")
        f.write(f"Overall Accuracy : {accuracy:.4f}\n\n")
        f.write(report_str)
        f.write("\n\nConfusion Matrix (rows=actual, cols=predicted):\n")
        f.write(f"Classes: {list(le.classes_)}\n\n")
        f.write(np.array2string(cm, separator=", "))
        f.write("\n")
    print(f"[save] Classification report -> {path}", flush=True)

def save_model(model, out_dir: str):
    path = os.path.join(out_dir, "rf_model.pkl")
    with open(path, "wb") as f:
        pickle.dump(model, f)
    print(f"[save] Trained model -> {path}", flush=True)

# ─── Main ─────────────────────────────────────────────────────────────────────
def main():
    args = parse_args()
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Load
    train_df = load_csv(TRAIN_CSV, "train")
    test_df  = load_csv(TEST_CSV,  "test")

    if LABEL_COL not in train_df.columns:
        sys.exit(f"[error] '{LABEL_COL}' column not found in training data.")

    X_train = train_df.drop(columns=[LABEL_COL]).values.astype(np.float32)
    y_train_raw = train_df[LABEL_COL].astype(str).values
    X_test  = test_df.drop(columns=[LABEL_COL]).values.astype(np.float32)
    y_test_raw  = test_df[LABEL_COL].astype(str).values

    print(f"\n[dist] Training class distribution:", flush=True)
    for label, count in sorted(Counter(y_train_raw).items()):
        print(f"       {label}: {count:,}", flush=True)

    # 2. Encode labels
    y_train_enc, y_test_enc, le = encode_labels(y_train_raw, y_test_raw)
    save_label_map(le, OUT_DIR)

    # 3. Impute any residual NaN / Inf (safety net)
    print("[prep] Imputing residual NaN/Inf with column medians …", flush=True)
    X_train_df = pd.DataFrame(X_train)
    X_train_df.replace([np.inf, -np.inf], np.nan, inplace=True)
    X_train_df.fillna(X_train_df.median(), inplace=True)
    X_train = X_train_df.values.astype(np.float32)

    X_test_df = pd.DataFrame(X_test)
    X_test_df.replace([np.inf, -np.inf], np.nan, inplace=True)
    X_test_df.fillna(X_test_df.median(), inplace=True)
    X_test = X_test_df.values.astype(np.float32)

    # 4. SMOTE
    X_res, y_res = apply_smote(X_train, y_train_enc, args.smote_k)

    # 4. Train
    print(f"\n[train] Fitting Random Forest "
          f"(n_estimators={args.n_estimators}, max_depth={args.max_depth}, "
          f"n_jobs={args.n_jobs}) …", flush=True)
    t0 = time.time()
    rf = RandomForestClassifier(
        n_estimators=args.n_estimators,
        max_depth=args.max_depth,
        n_jobs=args.n_jobs,
        random_state=SEED,
        class_weight="balanced",   # belt-and-suspenders alongside SMOTE
        verbose=0,
    )
    rf.fit(X_res, y_res)
    elapsed = time.time() - t0
    print(f"[train] Done in {elapsed:.1f}s", flush=True)

    # 5. Evaluate
    print("\n[eval] Evaluating on held-out test set …", flush=True)
    y_pred = rf.predict(X_test)
    accuracy = accuracy_score(y_test_enc, y_pred)
    report_str = classification_report(
        y_test_enc, y_pred,
        target_names=le.classes_,
        zero_division=0,
    )
    cm = confusion_matrix(y_test_enc, y_pred)

    print(f"\n{'='*70}")
    print("  CLASSIFICATION REPORT")
    print(f"{'='*70}")
    print(f"Overall Accuracy: {accuracy:.4f}\n")
    print(report_str)

    # 6. Save outputs
    save_report(report_str, cm, le, accuracy, OUT_DIR)
    save_model(rf, OUT_DIR)

    print("\n[done] All outputs written to:", OUT_DIR)

if __name__ == "__main__":
    main()
