# Data Cleansing Pipeline Documentation

This document summarizes the data cleansing pipeline for the IDS dataset, from initial aggregation to the final, fully cleansed CSV ready for modeling. All steps are performed sequentially, with each script outputting to a new file and the final result in `combined_MachineLearningCVE_final.csv`.


## 1. Data Aggregation & Header Normalization
- **Combine CSVs:** All ISCX flow CSVs were merged into a single file (`combined_MachineLearningCVE.csv`) for unified processing.
- **Header Normalization:** `normalize_headers.py` cleans and standardizes all column headers, removes BOMs/hidden chars, and ensures uniqueness. Output: `normalized_headers/combined_MachineLearningCVE.csv`.

## 2. Label Normalization
- **Label Mapping:** Attack labels and benign labels were standardized to ensure consistent string values across the dataset.


## 3. Constant and Near-Constant Feature Removal (Rare-Attack Aware)
- **Rarity Analysis:** Each column is analyzed for unique value counts and frequency distributions.
- **Drop Constant Features:** Columns with only one unique value are dropped.
- **Drop Near-Constant Features (Rare-Attack Aware):** Columns with >99.9% identical values are dropped only if their rare values do not co-occur with rare attack labels. This ensures only features that help detect rare attacks are kept.
- **Rare Attack Identification:** Attack types appearing in <0.1% of rows are flagged as rare. Columns with rare values are only kept if those values are present in flows labeled as rare attacks.
- **Dropped Columns Log:** A log file is generated listing all dropped columns.


## 4. Outlier Handling (Exclusive Rare-Attack Aware)
- **Exclusive Outlier Capping:** Outliers are capped only if they appear with both rare and non-rare attacks (or only non-rare). Outliers exclusive to rare attacks are preserved to maximize attack signal retention.
- **Audit Log:** All capping actions are logged for transparency.


## 5. Missing Value Imputation
- **Explicit Column Mapping:** Columns with NaN/inf values are imputed with 0 based on domain logic (e.g., rate features, std/variance, IAT stats).
- **N/A Columns:** Columns recommended as N/A (e.g., flag counts, basic counts, time totals) are left untouched.
- **Imputation Report:** A CSV report is generated to document imputed columns and actions taken.
## 6. Drop Highly Correlated Features
- **Correlation Matrix:** A sample-based correlation matrix is computed.
- **Drop Highly Correlated Features:** Features with absolute correlation ≥ 0.95 are removed to reduce redundancy and prevent multicollinearity. Output: `combined_MachineLearningCVE_final.csv`.


## 7. Outputs and Artifacts
- **Versioned CSVs:** Each step produces a new CSV artifact for traceability.
- **Final Output:** The fully cleansed, ready-for-modeling file is `combined_MachineLearningCVE_final.csv`.
- **Reports:** Mapping files, correlation heatmaps, imputation reports, and dropped column logs are saved for auditability.


## 8. Script Organization
- Scripts are organized in `scripts/cleaning` and `scripts/analysis` for modularity and reproducibility. Each script accepts custom input/output arguments for seamless pipeline chaining.


---

This pipeline ensures the dataset is clean, consistent, and ready for feature engineering and model training, with each step documented and auditable. The rare-attack-aware logic maximizes attack signal retention while reducing noise. All scripts are now fully compatible for sequential execution, producing a single source of truth for modeling.
