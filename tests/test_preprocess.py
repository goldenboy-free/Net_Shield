"""
tests/test_preprocess.py
────────────────────────
Unit tests for src/preprocess.py helper functions.
Run with:  uv run pytest tests/ -v
"""

import pandas as pd
import pytest
from sklearn.preprocessing import LabelEncoder, StandardScaler

from src.config import CATEGORICAL_COLUMNS


# ── Fixture ───────────────────────────────────────────────────────────────────

@pytest.fixture()
def sample_df() -> pd.DataFrame:
    """Minimal synthetic DataFrame mimicking raw KDD structure (after difficulty_level dropped)."""
    return pd.DataFrame({
        "duration":       [0, 1, 2, 5],
        "protocol_type":  ["tcp", "udp", "tcp", "icmp"],
        "service":        ["http", "ftp", "http", "eco_i"],
        "flag":           ["SF", "SF", "REJ", "SF"],
        "src_bytes":      [100, 200, 0, 50],
        "dst_bytes":      [0, 0, 0, 0],
        "land":           [0, 0, 0, 0],
        "wrong_fragment": [0, 0, 0, 0],
        "urgent":         [0, 0, 0, 0],
        "hot":            [0, 0, 0, 0],
        "num_failed_logins":  [0, 0, 0, 0],
        "logged_in":      [1, 0, 0, 0],
        "num_compromised":[0, 0, 0, 0],
        "root_shell":     [0, 0, 0, 0],
        "su_attempted":   [0, 0, 0, 0],
        "num_root":       [0, 0, 0, 0],
        "num_file_creations": [0, 0, 0, 0],
        "num_shells":     [0, 0, 0, 0],
        "num_access_files":   [0, 0, 0, 0],
        "num_outbound_cmds":  [0, 0, 0, 0],
        "is_host_login":  [0, 0, 0, 0],
        "is_guest_login": [0, 0, 0, 0],
        "count":          [1, 2, 3, 4],
        "srv_count":      [1, 2, 3, 4],
        "serror_rate":    [0.0, 0.0, 1.0, 0.0],
        "srv_serror_rate":[0.0, 0.0, 1.0, 0.0],
        "rerror_rate":    [0.0, 0.0, 0.0, 0.0],
        "srv_rerror_rate":[0.0, 0.0, 0.0, 0.0],
        "same_srv_rate":  [1.0, 1.0, 0.0, 1.0],
        "diff_srv_rate":  [0.0, 0.0, 1.0, 0.0],
        "srv_diff_host_rate": [0.0] * 4,
        "dst_host_count": [255, 10, 5, 100],
        "dst_host_srv_count":     [255, 10, 5, 100],
        "dst_host_same_srv_rate": [1.0] * 4,
        "dst_host_diff_srv_rate": [0.0] * 4,
        "dst_host_same_src_port_rate":  [0.0] * 4,
        "dst_host_srv_diff_host_rate":  [0.0] * 4,
        "dst_host_serror_rate":         [0.0] * 4,
        "dst_host_srv_serror_rate":     [0.0] * 4,
        "dst_host_rerror_rate":         [0.0] * 4,
        "dst_host_srv_rerror_rate":     [0.0] * 4,
        "label": ["normal", "neptune", "normal", "smurf"],
    })


# ── Tests ─────────────────────────────────────────────────────────────────────

def test_convert_label_normal():
    from src.preprocess import convert_label
    assert convert_label("normal") == 0


def test_convert_label_attack():
    from src.preprocess import convert_label
    assert convert_label("neptune") == 1
    assert convert_label("smurf") == 1
    assert convert_label("rootkit") == 1


def test_label_binarisation(sample_df):
    from src.preprocess import convert_label
    df = sample_df.copy()
    df["target"] = df["label"].apply(convert_label)
    assert df.loc[0, "target"] == 0   # normal
    assert df.loc[2, "target"] == 0   # normal
    assert df.loc[1, "target"] == 1   # neptune (attack)
    assert df.loc[3, "target"] == 1   # smurf   (attack)


def test_encode_categoricals_fit_on_union(sample_df):
    """Encoder fit on union: no unseen-category errors on test data."""
    df = sample_df.copy()
    # Simulate train/test split with one unique value only in test
    train = df.iloc[:2].copy()
    test  = df.iloc[2:].copy()

    encoders = {}
    for col in CATEGORICAL_COLUMNS:
        enc = LabelEncoder()
        all_vals = pd.concat([train[col], test[col]]).astype(str)
        enc.fit(all_vals)
        train[col] = enc.transform(train[col].astype(str))
        test[col]  = enc.transform(test[col].astype(str))
        encoders[col] = enc

    # All values should be non-negative integers — no KeyError / ValueError
    for col in CATEGORICAL_COLUMNS:
        assert train[col].dtype in ("int32", "int64", int)
        assert test[col].dtype  in ("int32", "int64", int)


def test_no_nulls_after_encoding(sample_df):
    df = sample_df.copy()
    for col in CATEGORICAL_COLUMNS:
        enc = LabelEncoder()
        all_vals = df[col].astype(str)
        enc.fit(all_vals)
        df[col] = enc.transform(all_vals)
    assert not df.isnull().any().any()


def test_scaler_mean_near_zero(sample_df):
    """StandardScaler fitted on train should produce near-zero column means."""
    df = sample_df.copy()
    for col in CATEGORICAL_COLUMNS:
        enc = LabelEncoder()
        df[col] = enc.fit_transform(df[col].astype(str))
    df["target"] = df["label"].apply(lambda x: 0 if x == "normal" else 1)
    df = df.drop(columns=["label"])

    feature_cols = [c for c in df.columns if c != "target"]
    scaler = StandardScaler()
    scaled = scaler.fit_transform(df[feature_cols])
    means  = scaled.mean(axis=0)
    assert all(abs(m) < 1e-9 for m in means), "Feature means not near-zero after scaling"
