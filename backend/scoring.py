"""
Nexus AI — Fraud Risk Scoring
Computes a weighted composite risk score with human-readable explanations.
"""

WEIGHTS = {
    "anomaly": 0.25,
    "behavior": 0.25,
    "correlation": 0.25,
    "financial": 0.25,
}

# Thresholds for financial impact normalization
MAX_TRANSACTION_AMOUNT = 100_000  # ₹1,00,000


def _financial_impact(events: list[dict]) -> float:
    """Normalize the maximum transaction amount in the incident to 0–1."""
    max_amt = max((e.get("amount", 0) or 0) for e in events)
    return min(max_amt / MAX_TRANSACTION_AMOUNT, 1.0)


def score_incident(incident: dict) -> dict:
    """
    Compute fraud risk score for an incident.
    Returns the incident dict enriched with risk_score and risk_explanation.
    """
    from backend.threat_intel import check_ioc_matches

    events = incident["events"]

    # Threat Intel Check
    intel_matches = check_ioc_matches(events)

    # Average anomaly score across events
    anomaly_scores = [e.get("anomaly_score", 0) for e in events]
    avg_anomaly = sum(anomaly_scores) / len(anomaly_scores) if anomaly_scores else 0.0

    # Average behavior score across events
    behavior_scores = [e.get("behavior_score", 0) for e in events]
    avg_behavior = sum(behavior_scores) / len(behavior_scores) if behavior_scores else 0.0

    correlation = incident.get("correlation_strength", 0.0)
    financial = _financial_impact(events)

    # Weighted composite
    risk_score = (
        WEIGHTS["anomaly"] * avg_anomaly
        + WEIGHTS["behavior"] * avg_behavior
        + WEIGHTS["correlation"] * correlation
        + WEIGHTS["financial"] * financial
    )
    
    # Force high risk if Threat Intel matched
    if intel_matches:
        risk_score = max(risk_score + 0.4, 0.85)

    risk_score = round(min(risk_score, 1.0), 4)

    # Build explanation
    explanation = []
    
    if intel_matches:
        explanation.extend(intel_matches)
        
    if avg_anomaly > 0.3:
        explanation.append(f"Anomaly detection flagged (avg {avg_anomaly:.2f}) (+{WEIGHTS['anomaly'] * avg_anomaly:.2f})")
    if avg_behavior > 0.2:
        explanation.append(f"Behavioral deviation detected (avg {avg_behavior:.2f}) (+{WEIGHTS['behavior'] * avg_behavior:.2f})")
    if correlation > 0.4:
        explanation.append(f"Strong event correlation ({incident['event_count']} events) (+{WEIGHTS['correlation'] * correlation:.2f})")
    if financial > 0.1:
        max_amt = max((e.get("amount", 0) or 0) for e in events)
        explanation.append(f"Financial impact ₹{max_amt:,.0f} (+{WEIGHTS['financial'] * financial:.2f})")

    # Collect behavior flags
    all_flags = []
    for e in events:
        flags = e.get("behavior_flags", [])
        if isinstance(flags, list):
            all_flags.extend([f for f in flags if f != "Normal behavior"])
    if all_flags:
        explanation.extend(list(set(all_flags))[:5])

    if not explanation:
        explanation.append("Low risk — routine activity")

    incident["risk_score"] = risk_score
    incident["risk_explanation"] = explanation
    return incident
