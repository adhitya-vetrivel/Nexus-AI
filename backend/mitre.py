"""
Nexus AI — MITRE ATT&CK + FinTech Threat Mapping
Maps event types to MITRE ATT&CK techniques with FinTech context.
"""

MITRE_MAP = {
    "failed_login": {
        "technique_id": "T1110",
        "technique_name": "Brute Force",
        "tactic": "Credential Access",
        "fintech_context": "Repeated authentication failures may indicate credential stuffing against banking APIs.",
    },
    "api_call": {
        "technique_id": "T1499",
        "technique_name": "Endpoint Denial of Service",
        "tactic": "Impact",
        "fintech_context": "API flooding can overwhelm payment gateways and disrupt transactions.",
    },
    "kyc_update": {
        "technique_id": "T1098",
        "technique_name": "Account Manipulation",
        "tactic": "Persistence",
        "fintech_context": "KYC changes after unauthorized access enable persistent control of financial accounts.",
    },
    "privilege_escalation": {
        "technique_id": "T1068",
        "technique_name": "Exploitation for Privilege Escalation",
        "tactic": "Privilege Escalation",
        "fintech_context": "Elevating privileges within payment systems to authorize high-value transfers.",
    },
    "payment": {
        "technique_id": "T1657",
        "technique_name": "Financial Theft",
        "tactic": "Impact",
        "fintech_context": "Unauthorized payments or fraudulent UPI/wallet transactions causing direct financial loss.",
    },
    "wallet_transfer": {
        "technique_id": "T1657",
        "technique_name": "Financial Theft",
        "tactic": "Impact",
        "fintech_context": "Rapid wallet fund transfers to mule accounts or external wallets.",
    },
    "file_access": {
        "technique_id": "T1005",
        "technique_name": "Data from Local System",
        "tactic": "Collection",
        "fintech_context": "Accessing sensitive financial records or customer PII from local storage.",
    },
}


def map_mitre(incident: dict) -> dict:
    """Enrich incident with MITRE ATT&CK technique mappings."""
    events = incident["events"]
    techniques = {}

    for event in events:
        etype = event.get("event_type", "")
        if etype in MITRE_MAP:
            tid = MITRE_MAP[etype]["technique_id"]
            if tid not in techniques:
                techniques[tid] = {
                    **MITRE_MAP[etype],
                    "event_count": 0,
                }
            techniques[tid]["event_count"] += 1

    incident["mitre_techniques"] = list(techniques.values())
    return incident
