# Split Folder Documentation

## Purpose
This folder contains scripts and documentation for splitting IDS/flow datasets for modeling and evaluation.

## Split Methods
- **Stratified Split**: Divides data so each subset preserves the original class distribution (e.g., attack types, benign/malicious). Useful for imbalanced datasets.
- **Session-Based Split**: Groups flows by session, ensuring all flows from a session are in the same split.
- **Random Split**: Divides data randomly, without regard to class or session.

## Usage
- Place splitting scripts here (e.g., `stratified_split.py`, `session_split.py`).
- Outputs and logs should be saved in the appropriate data folders (e.g., `data/splits/`, `data/logs/`).

## Best Practices
- Always check for required columns (e.g., 'Label', 'Session') before splitting.
- Log split statistics for reproducibility and auditability.
- Use clear naming conventions for scripts and outputs.

## Example
- To perform a stratified split, use `stratified_split.py` and ensure the 'Label' column exists in your dataset.

---

For questions or further customization, update this README or add new scripts as needed.