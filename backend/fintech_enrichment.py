"""
Nexus AI — Enrichment Module
Appends simulated advanced FinTech/AML compliance metrics to the incident payload.
"""

import random

def get_hash_seed(incident: dict) -> int:
    """Generate a deterministic seed based on incident events to keep mock data stable."""
    v = str(incident.get("incident_id", "0"))
    if incident.get("users"):
        v += str(incident["users"][0])
    return hash(v)

def enrich_fintech_metrics(incident: dict) -> dict:
    """Inject metrics for Mule graphing, BIN velocity, KYC, Fiat-Crypto, and Chargebacks."""
    seed = get_hash_seed(incident)
    random.seed(seed)
    
    # 1. KYC / Identity Status
    kyc_statuses = [
        "Verified (Standard)",
        "Degraded - Deepfake Liveness Spoof Detected",
        "Expired - Documents out of date",
        "Synthetic Identity - SSN linked to deceased individual",
        "Verified (Enhanced Due Diligence)"
    ]
    # Biased towards bad outcomes if risk score is high
    risk = incident.get("risk_score", 0.5)
    if risk > 0.7:
        weights = [10, 30, 20, 30, 10]
    else:
        weights = [70, 5, 10, 5, 10]
    incident["kyc_status"] = random.choices(kyc_statuses, weights=weights)[0]

    # 2. BIN Velocity
    if random.random() < (risk * 0.8):
        incident["bin_velocity_anomalies"] = f"Abnormal: {random.randint(4, 15)} unique prepaid cards linked across 3 foreign BINs within 10 minutes."
    else:
        incident["bin_velocity_anomalies"] = None

    # 3. Fiat-to-Crypto
    incident["fiat_to_crypto_risk"] = random.random() < (risk * 0.5)
    if incident["fiat_to_crypto_risk"]:
        incident["fiat_to_crypto_details"] = "Target account maps to known cold-storage extraction IP (Tornado Cash router)."
    
    # 4. Chargeback Exposure
    events = incident.get("events", [])
    total_val = sum(e.get("amount", 0) for e in events if e.get("amount", 0) > 0)
    incident["chargeback_exposure_usd"] = total_val
    incident["chargeback_probability_pct"] = min(100, int((risk * 100) + random.randint(-10, 10)))

    # 5. Mule Graph Targets (multi-hop)
    mule_targets = []
    if risk > 0.6:
        num_hops = random.randint(2, 5)
        for i in range(num_hops):
            mule_targets.append(f"MULE-ACCT-{random.randint(1000, 9999)}")
    incident["mule_graph_data"] = mule_targets

    return incident
