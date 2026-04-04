"""
Nexus AI — Multi-Step Agent Orchestrator
Coordinates Analyzer and Response agents for autonomous IR.
"""

from backend.ingestion import ingest
from backend.anomaly import detect_anomalies
from backend.ueba import analyze_behavior
from backend.correlation import correlate_events
from backend.scoring import score_incident
from backend.classification import classify_incident
from backend.mitre import map_mitre
from backend.timeline import build_timeline
from backend.playbook_fixed import generate_playbook
from backend.fintech_enrichment import enrich_fintech_metrics


def _serialize_incident(incident: dict) -> dict:
    """Convert pandas types to JSON-serializable primitives and strip NaNs."""
    import pandas as pd
    import numpy as np
    import math

    def convert(obj, key=None):
        if isinstance(obj, (pd.Timestamp, pd.DatetimeTZDtype)):
            return obj.isoformat()
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, (np.floating, float)):
            # Explicit check for NaN/Inf
            if np.isnan(obj) or np.isinf(obj) or math.isnan(obj):
                if key:
                    print(f"[DEBUG] Found NaN in key: {key}")
                return 0.0
            return float(obj)
        if isinstance(obj, np.ndarray):
            return [convert(i) for i in obj.tolist()]
        if isinstance(obj, set):
            return sorted([convert(i) for i in list(obj)])
        if obj is None:
            return None
        return obj

    def walk(d, key=None):
        if isinstance(d, dict):
            return {str(k): walk(v, k) for k, v in d.items()}
        if isinstance(d, list):
            return [walk(i) for i in d]
        return convert(d, key)

    try:
        return walk(incident)
    except Exception as e:
        print(f"[ERROR] Serialization failed: {e}")
        # Final emergency fallback: convert everything to string if it fails
        return {k: str(v) for k, v in incident.items()}



def run_analysis_pipeline(raw_logs: list[dict]) -> dict:
    """
    Full pipeline orchestration:
    Ingestion → Anomaly → UEBA → Correlation → Scoring →
    Classification → MITRE → Timeline → Playbook
    """
    # Step 1: Ingest & normalize
    df = ingest(raw_logs)

    # Step 2: Anomaly detection
    df = detect_anomalies(df)

    # Step 3: Behavioral analytics
    df = analyze_behavior(df)

    # Step 4: Correlation — group into incidents
    incidents = correlate_events(df)

    # If no correlated incidents, treat all events as one incident
    if not incidents:
        incidents = [{
            "incident_id": "INC-0001",
            "events": df.to_dict(orient="records"),
            "users": list(df["user_id"].unique()),
            "ips": list(df["ip_address"].unique()),
            "devices": list(df["device_id"].unique()),
            "correlation_strength": 0.1,
            "event_count": len(df),
            "time_span_seconds": (df["timestamp"].max() - df["timestamp"].min()).total_seconds() if len(df) > 1 else 0,
        }]

    # Step 5–9: Process each incident
    results = []
    for incident in incidents:
        incident = score_incident(incident)
        incident = classify_incident(incident)
        incident = map_mitre(incident)
        incident = build_timeline(incident)
        incident = generate_playbook(incident)
        incident = enrich_fintech_metrics(incident)
        results.append(_serialize_incident(incident))

    # Sort by risk score descending
    results.sort(key=lambda x: x.get("risk_score", 0), reverse=True)

    return {
        "total_events_processed": len(df),
        "incidents_detected": len(results),
        "incidents": results,
    }
