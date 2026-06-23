import pandas as pd
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from src.config import TEST_PROCESSED, MODEL_PATH, REPORTS_DIR, METRICS_PATH, CONFUSION_MATRIX_PATH


def evaluate():
    df = pd.read_csv(TEST_PROCESSED)

    X = df.drop(columns=["target"])
    y = df["target"]

    model = joblib.load(MODEL_PATH)
    preds = model.predict(X)
    proba = model.predict_proba(X)[:, 1]

    label_names = ["Normal", "Attack"]

    # ── Console output ────────────────────────────────────────────────────────
    print("Test Accuracy:", round(accuracy_score(y, preds), 4))
    print("\nClassification Report:")
    report = classification_report(y, preds, target_names=label_names)
    print(report)
    print("Confusion Matrix:")
    print(confusion_matrix(y, preds))

    # ── Save metrics.txt ──────────────────────────────────────────────────────
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    metrics = {
        "Accuracy":          accuracy_score(y, preds),
        "Precision (macro)": precision_score(y, preds, average="macro", zero_division=0),
        "Recall (macro)":    recall_score(y, preds, average="macro",    zero_division=0),
        "F1 (macro)":        f1_score(y, preds, average="macro",        zero_division=0),
        "F1 (weighted)":     f1_score(y, preds, average="weighted",     zero_division=0),
        "ROC-AUC":           roc_auc_score(y, proba),
    }

    lines = ["NetShield-ML — Evaluation Metrics", "=" * 50, ""]
    for k, v in metrics.items():
        lines.append(f"{k:<25s}: {v:.4f}")
    lines += ["", "Classification Report:", "-" * 50, report]
    METRICS_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nMetrics saved  -> {METRICS_PATH}")

    # ── Save confusion_matrix.png ─────────────────────────────────────────────
    cm  = confusion_matrix(y, preds)
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=label_names,
        yticklabels=label_names,
        ax=ax,
        linewidths=0.5,
    )
    ax.set_xlabel("Predicted", fontsize=12)
    ax.set_ylabel("Actual",    fontsize=12)
    ax.set_title("Confusion Matrix — NetShield-ML", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(CONFUSION_MATRIX_PATH, dpi=150)
    plt.close(fig)
    print(f"Confusion matrix saved -> {CONFUSION_MATRIX_PATH}")


if __name__ == "__main__":
    evaluate()