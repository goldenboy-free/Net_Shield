"""
tests/test_predict.py
─────────────────────
Unit tests for src/predict.py — mocks all disk artefacts so tests run
without needing a trained model on disk.
Run with:  uv run pytest tests/ -v
"""

from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd
import pytest


# ── Sample fixture ────────────────────────────────────────────────────────────

@pytest.fixture()
def raw_sample() -> dict:
    """A raw (unscaled, string-categorical) network traffic sample."""
    return {
        "duration": 0,
        "protocol_type": "tcp",
        "service": "http",
        "flag": "SF",
        "src_bytes": 181,
        "dst_bytes": 5450,
        "land": 0, "wrong_fragment": 0, "urgent": 0, "hot": 0,
        "num_failed_logins": 0, "logged_in": 1, "num_compromised": 0,
        "root_shell": 0, "su_attempted": 0, "num_root": 0,
        "num_file_creations": 0, "num_shells": 0, "num_access_files": 0,
        "num_outbound_cmds": 0, "is_host_login": 0, "is_guest_login": 0,
        "count": 8, "srv_count": 8,
        "serror_rate": 0.0, "srv_serror_rate": 0.0,
        "rerror_rate": 0.0, "srv_rerror_rate": 0.0,
        "same_srv_rate": 1.0, "diff_srv_rate": 0.0, "srv_diff_host_rate": 0.0,
        "dst_host_count": 9, "dst_host_srv_count": 9,
        "dst_host_same_srv_rate": 1.0, "dst_host_diff_srv_rate": 0.0,
        "dst_host_same_src_port_rate": 0.11, "dst_host_srv_diff_host_rate": 0.0,
        "dst_host_serror_rate": 0.0, "dst_host_srv_serror_rate": 0.0,
        "dst_host_rerror_rate": 0.0, "dst_host_srv_rerror_rate": 0.0,
    }


# ── Mock helpers ──────────────────────────────────────────────────────────────

def _make_mocks(prediction: int, prob: list[float]):
    """Return (mock_model, mock_scaler, mock_encoders) for a given prediction."""
    model = MagicMock()
    model.predict.return_value       = np.array([prediction])
    model.predict_proba.return_value = np.array([prob])

    scaler = MagicMock()
    scaler.transform.side_effect = lambda x: x   # identity — no scaling

    # Encoders: identity transform for categorical columns
    encoders = {}
    for col in ["protocol_type", "service", "flag"]:
        enc = MagicMock()
        enc.transform.side_effect = lambda vals, **kw: np.zeros(len(vals), dtype=int)
        encoders[col] = enc

    return model, scaler, encoders


# ── Tests ─────────────────────────────────────────────────────────────────────

@patch("src.predict.joblib.load")
def test_predict_normal(mock_load, raw_sample):
    model, scaler, encoders = _make_mocks(0, [0.9, 0.1])
    mock_load.side_effect   = [model, scaler, encoders]

    from src.predict import predict_sample
    result = predict_sample(raw_sample)

    assert result["prediction"] == "Normal"
    assert result["normal_probability"] == pytest.approx(0.9, abs=1e-4)
    assert result["attack_probability"] == pytest.approx(0.1, abs=1e-4)


@patch("src.predict.joblib.load")
def test_predict_attack(mock_load, raw_sample):
    model, scaler, encoders = _make_mocks(1, [0.05, 0.95])
    mock_load.side_effect   = [model, scaler, encoders]

    from src.predict import predict_sample
    result = predict_sample(raw_sample)

    assert result["prediction"] == "Attack"
    assert result["attack_probability"] == pytest.approx(0.95, abs=1e-4)


@patch("src.predict.joblib.load")
def test_result_has_required_keys(mock_load, raw_sample):
    model, scaler, encoders = _make_mocks(0, [0.8, 0.2])
    mock_load.side_effect   = [model, scaler, encoders]

    from src.predict import predict_sample
    result = predict_sample(raw_sample)

    assert "prediction"          in result
    assert "normal_probability"  in result
    assert "attack_probability"  in result


@patch("src.predict.joblib.load")
def test_probabilities_sum_to_one(mock_load, raw_sample):
    model, scaler, encoders = _make_mocks(0, [0.72, 0.28])
    mock_load.side_effect   = [model, scaler, encoders]

    from src.predict import predict_sample
    result = predict_sample(raw_sample)

    total = result["normal_probability"] + result["attack_probability"]
    assert total == pytest.approx(1.0, abs=1e-4)


@patch("src.predict.joblib.load")
def test_probabilities_rounded_to_4dp(mock_load, raw_sample):
    model, scaler, encoders = _make_mocks(1, [0.123456789, 0.876543211])
    mock_load.side_effect   = [model, scaler, encoders]

    from src.predict import predict_sample
    result = predict_sample(raw_sample)

    for key in ["normal_probability", "attack_probability"]:
        val = result[key]
        assert val == round(val, 4), f"{key} not rounded to 4 d.p."
