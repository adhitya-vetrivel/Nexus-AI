"""
Nexus AI — Ingestion Module
Accepts raw FinTech logs and normalizes them into a standard schema.
"""

import pandas as pd
from datetime import datetime
from dateutil import parser as dateparser

REQUIRED_FIELDS = [
    "user_id", "account_id", "device_id", "ip_address",
    "timestamp", "event_type", "amount", "merchant_id", "status"
]

VALID_EVENT_TYPES = {
    "login", "payment", "api_call", "wallet_transfer", "kyc_update",
    "failed_login", "privilege_escalation", "file_access"
}


def normalize_event(raw: dict) -> dict:
    """Normalize a single raw event into the standard schema."""
    event = {}
    event["user_id"] = str(raw.get("user_id", "unknown"))
    event["account_id"] = str(raw.get("account_id", "unknown"))
    event["device_id"] = str(raw.get("device_id", "unknown"))
    event["ip_address"] = str(raw.get("ip_address", "0.0.0.0"))

    ts_raw = raw.get("timestamp", "")
    try:
        event["timestamp"] = dateparser.parse(str(ts_raw)).isoformat()
    except Exception:
        event["timestamp"] = datetime.utcnow().isoformat()

    etype = str(raw.get("event_type", "unknown")).lower().strip()
    # Map failed login status to explicit event type
    if etype == "login" and str(raw.get("status", "")).lower() == "failed":
        etype = "failed_login"
    event["event_type"] = etype

    amt = raw.get("amount")
    event["amount"] = float(amt) if amt is not None else 0.0

    event["merchant_id"] = raw.get("merchant_id") or None
    event["status"] = str(raw.get("status", "unknown")).lower()

    return event


def ingest(raw_logs: list[dict]) -> pd.DataFrame:
    """Ingest a list of raw log dicts and return a normalized DataFrame."""
    normalized = [normalize_event(r) for r in raw_logs]
    df = pd.DataFrame(normalized)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df
