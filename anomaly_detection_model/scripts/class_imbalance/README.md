# Class Imbalance Handling

## Purpose
This folder contains scripts and documentation for addressing class imbalance in IDS/flow datasets, especially for rare attack classes.

## Methods
- **Oversampling**: Increase samples of minority classes (e.g., SMOTE, random oversampling).
- **Undersampling**: Reduce samples of majority classes.
- **Class Weighting**: Adjust model training to penalize misclassification of minority classes.

## Usage
- Place scripts here to analyze, compare, and apply imbalance handling methods.
- Log results and class distributions for reproducibility.

## Best Practices
- Always analyze class distribution before applying any method.
- Compare multiple methods to select the best for your dataset.
- Use metrics like F1-score, recall, and precision for rare classes.

## Example Workflow
1. Analyze class distribution in train split.
2. Apply and compare oversampling, undersampling, and class weighting.
3. Log and visualize results.
4. Select the best method for your use case.

---

Update this README as you add scripts and results.