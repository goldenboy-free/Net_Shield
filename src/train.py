import time
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier

from src.config import TRAIN_PROCESSED, MODEL_PATH, MODEL_DIR, RF_PARAMS


def train():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(TRAIN_PROCESSED)
    X  = df.drop(columns=["target"])
    y  = df["target"]

    print(f"Training on {len(X)} samples with {X.shape[1]} features ...")
    print(f"Class balance: {y.value_counts().to_dict()}")
    print(f"RF params: n_estimators={RF_PARAMS['n_estimators']}, "
          f"max_features={RF_PARAMS['max_features']}, "
          f"min_samples_leaf={RF_PARAMS['min_samples_leaf']}")

    model = RandomForestClassifier(**RF_PARAMS)

    t0 = time.perf_counter()
    model.fit(X, y)
    elapsed = time.perf_counter() - t0

    print(f"Training complete in {elapsed:.1f}s")
    print(f"Top-5 features by importance:")
    importances = sorted(zip(X.columns, model.feature_importances_),
                         key=lambda x: x[1], reverse=True)[:5]
    for feat, imp in importances:
        print(f"  {feat:<35s} {imp:.4f}")

    joblib.dump(model, MODEL_PATH)
    print(f"Model saved at: {MODEL_PATH}")


if __name__ == "__main__":
    train()