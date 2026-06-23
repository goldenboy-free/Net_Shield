# Architecture

## Overview

NetShield-ML is a modular, file-based ML pipeline for network intrusion detection built on the **NSL-KDD** dataset.

```
Raw KDD text files
       │
       ▼
┌─────────────────┐
│  src/preprocess │  encode · scale · binarise labels
└────────┬────────┘
         │  train.csv / test.csv
         ▼
┌─────────────────┐
│   src/train     │  Random Forest (scikit-learn)
└────────┬────────┘
         │  ids_random_forest.pkl
         ▼
┌─────────────────┐     ┌──────────────────┐
│  src/evaluate   │     │   src/predict    │  batch / single-row CLI
└────────┬────────┘     └──────────────────┘
         │  metrics.txt · confusion_matrix.png
         ▼
┌─────────────────┐
│ src/live_sniffer│  Scapy → feature window → live classify
└─────────────────┘
```

---

## Component Breakdown

### `src/config.py`
Single source of truth for:
- File paths (raw data, processed CSVs, model artefacts, reports)
- NSL-KDD column names and categorical columns
- Random Forest hyper-parameters
- Sniffer defaults

### `src/preprocess.py`
| Step | Detail |
|------|--------|
| Load | `pd.read_csv` with explicit column names (no header in raw files) |
| Drop | `difficulty_level` column |
| Encode | `LabelEncoder` per categorical column (fit on union of train+test) |
| Binarise | `normal → 0`, all attacks → `1` |
| Scale | `StandardScaler` fitted on train, applied to both splits |
| Save | `train.csv`, `test.csv`, `label_encoders.pkl`, `scaler.pkl` |

### `src/train.py`
| Step | Detail |
|------|--------|
| CV | 5-fold, F1-weighted |
| Model | `RandomForestClassifier(n_estimators=200, class_weight='balanced')` |
| Output | `ids_random_forest.pkl` + top-10 feature importances table |

### `src/evaluate.py`
Metrics computed on the held-out test set:
- Accuracy, Precision, Recall, F1 (macro + weighted), ROC-AUC
- `confusion_matrix.png` via Seaborn heatmap

### `src/predict.py`
Click CLI with two modes:
- `--index N` — classify one row
- `--all` — classify every row, print Rich table

### `src/live_sniffer.py`
1. Scapy `sniff()` captures raw packets on the chosen interface
2. `PacketWindow` accumulates N packets (default 100)
3. Derives an approximation of the 41 KDD features
4. `StandardScaler.transform()` + `clf.predict()` → verdict
5. Live Rich table refreshed every 2 s

---

## Data Flow Diagram

```
[Network Interface]
        │  raw packets
        ▼
  PacketWindow (N pkts)
        │  feature vector (41-d)
        ▼
  StandardScaler.transform()
        │  scaled vector
        ▼
  RandomForest.predict()
        │  0 / 1
        ▼
  [Rich Live Table]  →  console output
```

---

## Design Decisions

| Decision | Rationale |
|----------|-----------|
| Random Forest | High accuracy on tabular data, interpretable feature importances, fast inference |
| Binary classification | Simpler production threshold; multi-class can be re-enabled via `config.py` |
| `class_weight='balanced'` | NSL-KDD is imbalanced; balancing prevents the model from ignoring rare attack classes |
| `StandardScaler` | Required for distance-sensitive features; RF is tree-based but consistency helps ensemble |
| Joblib serialisation | Efficient pickle-compatible format; compatible with scikit-learn versioning |
