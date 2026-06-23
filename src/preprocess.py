import pandas as pd
import joblib
from sklearn.preprocessing import LabelEncoder, StandardScaler

from src.config import (
    TRAIN_RAW, TEST_RAW, TRAIN_PROCESSED, TEST_PROCESSED,
    MODEL_DIR, PROCESSED_DIR, ENCODER_PATH, SCALER_PATH,
    COLUMNS, CATEGORICAL_COLUMNS
)


def convert_label(label: str) -> int:
    return 0 if label == "normal" else 1


def load_data(path):
    return pd.read_csv(path, names=COLUMNS)


def preprocess():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    for path in [TRAIN_RAW, TEST_RAW]:
        if not path.exists():
            print(f"\n[ERROR] Raw data file not found: {path}")
            print("  Download NSL-KDD from: https://www.unb.ca/cic/datasets/nsl.html")
            print("  Place KDDTrain+.txt and KDDTest+.txt in:  data/raw/\n")
            return

    train_df = load_data(TRAIN_RAW)
    test_df = load_data(TEST_RAW)

    train_df.drop(columns=["difficulty_level"], inplace=True)
    test_df.drop(columns=["difficulty_level"], inplace=True)

    train_df["target"] = train_df["label"].apply(convert_label)
    test_df["target"] = test_df["label"].apply(convert_label)

    train_df.drop(columns=["label"], inplace=True)
    test_df.drop(columns=["label"], inplace=True)

    encoders = {}

    for col in CATEGORICAL_COLUMNS:
        encoder = LabelEncoder()
        # Fit on all values from both splits — no unseen categories in test
        all_values = pd.concat([train_df[col], test_df[col]]).astype(str)
        encoder.fit(all_values)
        train_df[col] = encoder.transform(train_df[col].astype(str))
        test_df[col] = encoder.transform(test_df[col].astype(str))
        encoders[col] = encoder

    X_train = train_df.drop(columns=["target"])
    X_test = test_df.drop(columns=["target"])

    scaler = StandardScaler()
    train_df[X_train.columns] = scaler.fit_transform(X_train)
    test_df[X_test.columns] = scaler.transform(X_test)

    train_df.to_csv(TRAIN_PROCESSED, index=False)
    test_df.to_csv(TEST_PROCESSED, index=False)

    joblib.dump(encoders, ENCODER_PATH)
    joblib.dump(scaler, SCALER_PATH)

    print("Preprocessing complete.")
    print(f"Saved: {TRAIN_PROCESSED}")
    print(f"Saved: {TEST_PROCESSED}")


if __name__ == "__main__":
    preprocess()