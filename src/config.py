from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
MODEL_DIR = BASE_DIR / "models"

TRAIN_RAW = RAW_DIR / "KDDTrain+.txt"
TEST_RAW = RAW_DIR / "KDDTest+.txt"

TRAIN_PROCESSED = PROCESSED_DIR / "train.csv"
TEST_PROCESSED = PROCESSED_DIR / "test.csv"

MODEL_PATH = MODEL_DIR / "ids_random_forest.pkl"
ENCODER_PATH = MODEL_DIR / "label_encoders.pkl"
SCALER_PATH = MODEL_DIR / "scaler.pkl"

REPORTS_DIR           = BASE_DIR / "reports"
METRICS_PATH          = REPORTS_DIR / "metrics.txt"
CONFUSION_MATRIX_PATH = REPORTS_DIR / "confusion_matrix.png"

CATEGORICAL_COLUMNS = ["protocol_type", "service", "flag"]

# ── Random Forest hyper-parameters ────────────────────────────────────────────
RF_PARAMS: dict = {
    "n_estimators":      300,
    "max_depth":         None,
    "min_samples_split": 2,
    "min_samples_leaf":  2,
    "max_features":      "sqrt",
    "class_weight":      "balanced",
    "n_jobs":            -1,
    "random_state":      42,
}

COLUMNS = [
    "duration", "protocol_type", "service", "flag", "src_bytes", "dst_bytes",
    "land", "wrong_fragment", "urgent", "hot", "num_failed_logins",
    "logged_in", "num_compromised", "root_shell", "su_attempted", "num_root",
    "num_file_creations", "num_shells", "num_access_files", "num_outbound_cmds",
    "is_host_login", "is_guest_login", "count", "srv_count", "serror_rate",
    "srv_serror_rate", "rerror_rate", "srv_rerror_rate", "same_srv_rate",
    "diff_srv_rate", "srv_diff_host_rate", "dst_host_count",
    "dst_host_srv_count", "dst_host_same_srv_rate", "dst_host_diff_srv_rate",
    "dst_host_same_src_port_rate", "dst_host_srv_diff_host_rate",
    "dst_host_serror_rate", "dst_host_srv_serror_rate", "dst_host_rerror_rate",
    "dst_host_srv_rerror_rate", "label", "difficulty_level"
]