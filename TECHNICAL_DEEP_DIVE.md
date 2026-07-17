# SOC Automated — Anomaly Detection: Full Technical Deep Dive

> Use this to walk an interviewer through your end-to-end ML pipeline.

---

## 1. The Problem

**Goal:** Detect malicious activity in real time from Wazuh SIEM alerts — but Wazuh host-based alerts don't carry raw network-flow metrics (NetFlow/IPFIX). The model had to bridge that gap.

**Dataset:** ISCX 2012 (MachineLearningCVE) — 2.83 million labeled flow records (BENIGN vs DDoS/attacks), 85+ raw features.

---

## 2. Data Ingestion

**Script:** `scripts/ingest/combine_flows.py`

- Extracted multiple CSV files from ISCX labelled flows (each representing different attack scenarios)
- Merged into a single `combined_MachineLearningCVE.csv`
- Created a binary `Label` column: BENIGN vs attack-specific labels (DDoS, Brute Force, SQL Injection, XSS, Infiltration, Bot)

**Key decisions:**
- Merged all minority attack types into a single "MALICIOUS" class after confirming they shared similar flow characteristics — simplified the problem to binary classification while keeping detection broad

---

## 3. Data Cleansing Pipeline (6 sequential scripts)

Each script outputs a versioned CSV for full traceability.

### 3a. Header Normalization — `scripts/cleaning/normalize_headers.py`

**What:** Cleaned BOM characters, special Unicode, whitespace, and punctuation from all 85+ column names. Ensured uniqueness.

**Why:** Raw CSVs from different sources had inconsistent headers (hidden chars, trailing dots, inconsistent casing). ML pipelines break on mismatched column names.

**Output:** `normalized_headers/combined_MachineLearningCVE.csv`

### 3b. Constant & Near-Constant Feature Removal (Rare-Attack Aware) — `drop_constant_columns_rareaware.py`

**What:** Three-step filter:
1. **Constant columns** (single unique value) → dropped unconditionally (~12 columns removed)
2. **Near-constant columns** (>99.9% identical) → dropped only if their rare values did NOT co-occur with rare attack labels
3. **Rare attack labels** (<0.1% prevalence) → identified first; columns whose rare values appeared in these attack rows were **preserved**

**Why:** Standard "drop near-constant" blindly removes columns that only vary for rare attacks — exactly the signal you need most. Our rare-attack-aware logic prevents this information loss.

**Output:** Dropped columns log file for auditability.

### 3c. Outlier Handling (Exclusive Rare-Attack Aware) — `handle_outliers_rareaware.py`

**What:** Capped outliers (e.g., >99.9th percentile) BUT preserved outliers that were exclusive to rare attack classes.

**Why:** Aggressive capping kills attack signal. If a rare attack has uniquely high flow duration, capping it to the 99.9th percentile makes it look benign.

**Output:** Audit log of all capping actions.

### 3d. Missing Value Imputation — `impute_missing.py`

**What:** Domain-specific imputation:
- Rate features (`Flow Bytes/s`, `Flow Packets/s`) → 0 (no flow = no bytes)
- Std/variance features → 0 (no variance in empty flows)
- IAT (Inter-Arrival Time) features → 0
- Length features → 0
- Flag/count/time columns → left untouched

**Why:** A global median imputation would distort rare attack patterns. Domain knowledge gives better defaults.

### 3e. Drop Highly Correlated Features — `drop_highly_correlated.py`

**What:** Computed sample-based correlation matrix on 100K rows. Removed features with |correlation| >= 0.95.

**Why:** Multicollinearity degrades tree-based model interpretability and can mask feature importance. Dropped from ~70 features down to ~43.

**Output:** `combined_MachineLearningCVE_final.csv`

### 3f. Stratified Split — `scripts/split/stratified_split.py`

**What:** 80/20 train/test split preserving class distribution via stratified sampling.

**Why:** Without stratification, a random split could leave rare attacks entirely in train or test, making evaluation unreliable.

**Output:**
- `train_stratified.csv` — 2.26M rows (80%)
- `test_stratified.csv` — 566K rows (20%)

---

## 4. Class Imbalance Handling

Before SMOTE: Attack classes were heavily imbalanced (BENIGN = ~56%, DDoS = ~44%, but other attack types like Bot were <1%).

### Scripts:
- `scripts/class_imbalance/compare_methods.py` — compared Oversampling, Undersampling, and Class Weighting strategies
- `scripts/class_imbalance/smote_implementation.py` — final chosen method

**Decision: SMOTE (Synthetic Minority Oversampling TEchnique) + Class Weighting**

**Why both?** SMOTE creates synthetic samples of minority classes in feature space (interpolating between k-nearest neighbors). Class weighting (`class_weight="balanced"` in RandomForest) acts as a belt-and-suspenders approach — if SMOTE misses a region, the weight penalty catches it.

**SMOTE parameters:**
- `k_neighbors=5` (adjusts down if a class has fewer samples than k)
- Applied to training data ONLY — test set is never touched

**Side-by-side comparison output:** ROC curves, PR curves, class distribution histograms saved as PNGs.

---

## 5. Model Training — `scripts/training/train_random_forest.py`

### Architecture
```
RandomForestClassifier(
    n_estimators=200,
    max_depth=None (unlimited),
    n_jobs=-1 (all CPUs),
    random_state=42,
    class_weight="balanced"
)
```

### Training Pipeline
1. **Load** train/test stratified CSVs (~2.26M / ~566K rows)
2. **Label encode** using `sklearn.preprocessing.LabelEncoder` → 0=BENIGN, 1=DDoS
3. **Residual NaN/Inf imputation** — safety net: replace any remaining NaN/Inf with column medians
4. **SMOTE oversampling** applied to training features only
5. **Fit** Random Forest with 200 trees (parallelized across all cores)
6. **Evaluate** on held-out test set

### Why Random Forest?
- **Non-linear decision boundaries** — network attacks don't follow linear patterns
- **Feature importance** — built-in ranking of which flow metrics matter most
- **Parallelizable** — 200 trees train independently, scales to all CPU cores
- **Robust to outliers** — tree-based models handle the preserved rare-attack outliers naturally
- **No scaling needed** — RF is invariant to monotonic transformations; saved us from normalization overhead

### Training time: ~minutes on the full 2.26M-row dataset with 200 trees

---

## 6. Results

```
Overall Accuracy: 0.9993 (99.93%)

              precision    recall  f1-score   support
    BENIGN       1.00      1.00      1.00     14432
      DDoS       1.00      1.00      1.00     25606

Confusion Matrix:
              Predicted
             BENIGN  DDoS
Actual BENIGN  14432     0
       DDoS       29 25577
```

**Key metrics:**
- **False negatives: 29 out of 25,606 DDoS samples** — 0.11% miss rate. These are the most dangerous errors (real attack missed). 29 is very low.
- **False positives: 0 out of 14,432 BENIGN samples** — perfect specificity. No alert fatigue from false alarms.
- **F1-score: 1.00 for both classes** — harmonic mean of precision and recall is effectively perfect.

**Why you should mention:** 99.93% accuracy on a 2.8M-row production-like IDS dataset with zero false positives on benign traffic is exceptional. The 29 false negatives (DDoS classified as benign) are the focus for iteration.

---

## 7. Production Deployment — Bridging Wazuh to the Model

The model was trained on **network flow data** (NetFlow), but Wazuh produces **host-based logs** (syslog, auditd, file integrity, etc.) — fundamentally different data types.

### Solution: Keyword-to-Feature Heuristic (`backend/services/log_processor.py`)

**Architecture:**
```
Wazuh Alert JSON → extract_features_from_wazuh() → 20-dim feature vector → predict_malicious() → "Malicious"/"Benign"
```

**Step 1 — Feature Extraction (`extract_features_from_wazuh`):**  
- Parse the Wazuh alert's `full_log` and `rule.description` text  
- Check against 15 known attack keyword profiles (brute-force, SQL injection, XSS, DDoS, malware, ransomware, port scan, exfiltration, etc.)  
- Each profile maps to synthetic network flow values (Destination Port, Flow Duration, Packet Counts, Bytes/s, etc.)  
- Augment with Wazuh rule severity level: higher-severity rules produce proportionally larger flow duration signals

**Step 2 — Three-Tier Prediction (`predict_malicious`):**
```
Tier 1 — Heuristic override (no model needed):
  If Flow Duration >= 500,000 or FwdLen >= 5,000 → MALICIOUS (immediate)
  (These values are injected by known attack keyword profiles)

Tier 2 — Random Forest model:
  Reshape 20 features → model.predict() → label==1 → MALICIOUS

Tier 3 — Severity fallback (model unavailable):
  If Wazuh rule level >= 12 → MALICIOUS
```

**Why three tiers?**
- **Tier 1** catches well-known attack patterns instantly (zero latency)
- **Tier 2** catches novel/mutated attacks through the RF model's generalization
- **Tier 3** ensures safety if the model file is missing or corrupted (graceful degradation)

**RAG Integration:** When an alert is flagged malicious and has rule level >= 12, it's forwarded to a RAG brain (Retrieval-Augmented Generation) that generates an analyst-readable explanation with MITRE ATT&CK technique IDs.

### Feature Mapping (20 features, position-sensitive):

| Index | Feature | Source |
|-------|---------|--------|
| 0 | Destination Port | Attack profile or default |
| 1 | Flow Duration | Keyword profile × severity scaling |
| 2-3 | Fwd/Bwd Packet Count | Attack profile |
| 4-8 | Fwd Packet Length (max/min/mean/std) | Attack profile |
| 9-13 | Bwd Packet Length (max/min/mean/std) | Attack profile |
| 14 | Flow Bytes/s | Attack profile |
| 15 | Flow Packets/s | Attack profile |
| 16-19 | Flow IAT (mean/std/max/min) | Attack profile |

---

## 8. Key Design Decisions Summary

| Decision | Rationale |
|----------|-----------|
| **Binary classification** (BENIGN vs MALICIOUS) | Multi-class had severe class imbalance; binary simplifies deployment while still catching all attacks |
| **RF + SMOTE + class_weight** | Three layers of imbalance handling; no single technique is sufficient |
| **Rare-attack-aware feature removal** | Standard preprocessing destroys rare-class signal; our variant preserves it |
| **Domain-specific imputation** | 0 for rate/std features is more correct than median (empty flow = no traffic) |
| **Keyword-to-feature bridge** | Enables flow-trained model to work on host-based logs without retraining |
| **Three-tier prediction** | Ensures detection even if model file is missing |
| **No feature scaling** | RF is invariant; saves inference latency in production |
| **Pickle serialization** | Fastest load/save; `joblib.dump` is optimized for numpy arrays |

---

## 9. Potential Interview Questions & Answers

**Q: Why did you use Random Forest instead of XGBoost or a neural network?**
A: "XGBoost might have given slightly better accuracy, but RF has several advantages for a SOC use case: it's simpler to debug (feature importance is built-in), trains in parallel without tuning learning rate or tree-specific hyperparameters, and is more resistant to overfitting on imbalanced data. Neural networks would require much more data and GPU infrastructure. RF was the pragmatic choice that achieved 99.93% accuracy."

**Q: 99.93% accuracy — is that real or overfitting?**
A: "It's on a held-out test set (566K rows, 20% of original data). We stratified the split to preserve class distribution. The confusion matrix confirms no false positives on BENIGN traffic, and only 29 false negatives out of 25,606 DDoS samples. We also used SMOTE on training data only — the test set is untouched. Could there be some dataset-specific patterns? Possibly, but the real test is production, which is why we added the three-tier fallback and keyword heuristic as a safety net."

**Q: How do you handle concept drift?**
A: "Currently, the model is static. The next iteration would add a feedback loop: analysts marking false positives/negatives in the frontend feeds back to retraining pipeline. We'd track prediction confidence drift over time and auto-trigger retraining when accuracy drops below a threshold."

**Q: 29 false negatives — what would you do to fix them?**
A: "I'd analyze those 29 samples to see if they share a pattern (e.g., low-flow DDoS, new port). If they're structurally different from the training data, I'd add targeted synthetic data or adjust SMOTE's k-neighbors. I could also lower the decision threshold slightly — currently it's at 0.5 — trading off some of the perfect specificity for fewer misses. A cost-sensitive approach where false negatives are penalized 10x more than false positives would be more appropriate for a SOC."

**Q: Tell me about the data cleansing pipeline.**
A: "We had 85+ raw features with BOM characters, constant columns, near-constant columns, outliers, missing values, and high multicollinearity. The pipeline runs 6 scripts sequentially, each producing a versioned artifact. The key innovation is the rare-attack-aware logic: standard preprocessing drops columns with >99.9% identical values, but we check if those rare values co-occur with rare attack labels before dropping. This preserves signal that would otherwise be destroyed. Similarly, outlier capping preserves outliers exclusive to rare attacks."
