"""
Nexus AI — Anomaly Detection Module
Uses PyOD IsolationForest to flag rare transaction patterns.
"""

import pandas as pd
import numpy as np
from pyod.models.iforest import IForest

# Numeric encoding for event types
EVENT_TYPE_MAP = {
    "login": 0,
    "failed_login": 1,
    "payment": 2,
    "api_call": 3,
    "wallet_transfer": 4,
    "kyc_update": 5,
    "privilege_escalation": 6,
    "file_access": 7,
}

STATUS_MAP = {"success": 0, "failed": 1, "unknown": 2}


def _encode_features(df: pd.DataFrame) -> np.ndarray:
    """Convert categorical fields into numeric feature matrix."""
    event_codes = df["event_type"].map(EVENT_TYPE_MAP).fillna(8).astype(float)
    status_codes = df["status"].map(STATUS_MAP).fillna(2).astype(float)
    amounts = df["amount"].fillna(0).astype(float)

    # Derive a simple hour feature
    hours = df["timestamp"].dt.hour.astype(float)

    features = np.column_stack([event_codes, status_codes, amounts, hours])
    return features


def detect_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """Run IsolationForest and add anomaly_score column (0–1)."""
    df = df.copy()

    if len(df) < 5:
        df["anomaly_score"] = 0.5
        return df

    features = _encode_features(df)

    model = IForest(
        n_estimators=100,
        contamination=0.15,
        random_state=42,
    )
    model.fit(features)

    # decision_function returns raw scores; normalize to 0–1
    raw_scores = model.decision_function(features)
    min_s, max_s = raw_scores.min(), raw_scores.max()
    if max_s - min_s > 0:
        normalized = (raw_scores - min_s) / (max_s - min_s)
    else:
        normalized = np.full_like(raw_scores, 0.5)

    # Invert so higher = more anomalous
    df["anomaly_score"] = 1.0 - normalized
    return df
