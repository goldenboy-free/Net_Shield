# Evaluation

## Metrics

NetShield-ML reports the following metrics on the held-out **KDDTest+** split:

| Metric | Description |
|--------|-------------|
| **Accuracy** | Overall fraction of correct predictions |
| **Precision (macro)** | Average precision across both classes, unweighted |
| **Recall (macro)** | Average recall across both classes, unweighted |
| **F1 (macro)** | Harmonic mean of macro precision and recall |
| **F1 (weighted)** | F1 weighted by class support — preferred for imbalanced data |
| **ROC-AUC** | Area under the Receiver Operating Characteristic curve |

---

## Confusion Matrix

The confusion matrix (`reports/confusion_matrix.png`) plots:

```
              Predicted Normal | Predicted Attack
Actual Normal        TN       |        FP
Actual Attack        FN       |        TP
```

- **FP (False Positive)** — Legitimate traffic flagged as an attack (alert fatigue risk)
- **FN (False Negative)** — Real attack that slips through (security risk)

---

## Typical Results on NSL-KDD (Random Forest)

The following figures are reference values from the literature and community benchmarks.
Actual results after training will be written to `reports/metrics.txt`.

| Metric | Expected Range |
|--------|----------------|
| Accuracy | 98 – 99 % |
| F1 (weighted) | 0.97 – 0.99 |
| ROC-AUC | 0.98 – 0.999 |

---

## Reproducing Results

```bash
# 1. Preprocess
python -m src.preprocess

# 2. Train
python -m src.train

# 3. Evaluate  → writes reports/metrics.txt + reports/confusion_matrix.png
python -m src.evaluate
```

---

## Cross-Validation

During training, 5-fold stratified cross-validation is performed on the training set.
The CV F1-weighted score is logged to the console and should be used to compare
hyper-parameter configurations before committing to a full evaluation.

---

## Interpreting Feature Importances

`src/train.py` prints the top-10 most important features after training.
Commonly the most predictive KDD features are:

1. `src_bytes`
2. `dst_bytes`
3. `count`
4. `serror_rate`
5. `dst_host_count`
6. `protocol_type`
7. `same_srv_rate`
8. `rerror_rate`
9. `flag`
10. `dst_host_srv_count`
