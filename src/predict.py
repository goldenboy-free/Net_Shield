import pandas as pd
import joblib

from src.config import MODEL_PATH, SCALER_PATH, ENCODER_PATH, CATEGORICAL_COLUMNS


def predict_sample(sample: dict):
    model    = joblib.load(MODEL_PATH)
    scaler   = joblib.load(SCALER_PATH)
    encoders = joblib.load(ENCODER_PATH)

    df = pd.DataFrame([sample])

    # 1. Encode categoricals (string → integer)
    for col in CATEGORICAL_COLUMNS:
        if col in df.columns and df[col].dtype == object:
            df[col] = encoders[col].transform(df[col].astype(str))

    # 2. Scale all features to match training distribution
    df[df.columns] = scaler.transform(df)

    prediction  = model.predict(df)[0]
    probability = model.predict_proba(df)[0]

    label = "Attack" if prediction == 1 else "Normal"

    return {
        "prediction": label,
        "normal_probability": round(float(probability[0]), 4),
        "attack_probability": round(float(probability[1]), 4),
    }


if __name__ == "__main__":
    # Raw (unscaled, unencoded) sample — pipeline handles transformation
    sample = {
        "duration": 0,
        "protocol_type": "tcp",
        "service": "http",
        "flag": "SF",
        "src_bytes": 181,
        "dst_bytes": 5450,
        "land": 0,
        "wrong_fragment": 0,
        "urgent": 0,
        "hot": 0,
        "num_failed_logins": 0,
        "logged_in": 1,
        "num_compromised": 0,
        "root_shell": 0,
        "su_attempted": 0,
        "num_root": 0,
        "num_file_creations": 0,
        "num_shells": 0,
        "num_access_files": 0,
        "num_outbound_cmds": 0,
        "is_host_login": 0,
        "is_guest_login": 0,
        "count": 8,
        "srv_count": 8,
        "serror_rate": 0.0,
        "srv_serror_rate": 0.0,
        "rerror_rate": 0.0,
        "srv_rerror_rate": 0.0,
        "same_srv_rate": 1.0,
        "diff_srv_rate": 0.0,
        "srv_diff_host_rate": 0.0,
        "dst_host_count": 9,
        "dst_host_srv_count": 9,
        "dst_host_same_srv_rate": 1.0,
        "dst_host_diff_srv_rate": 0.0,
        "dst_host_same_src_port_rate": 0.11,
        "dst_host_srv_diff_host_rate": 0.0,
        "dst_host_serror_rate": 0.0,
        "dst_host_srv_serror_rate": 0.0,
        "dst_host_rerror_rate": 0.0,
        "dst_host_srv_rerror_rate": 0.0,
    }

    print(predict_sample(sample))