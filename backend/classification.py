"""
Nexus AI — Fraud Classification
Classifies incidents into fraud categories based on event patterns.
"""


def classify_incident(incident: dict) -> dict:
    """
    Classify an incident into one of:
    Payment Fraud, Account Takeover, API Abuse, Wallet Fraud, Merchant Fraud
    """
    events = incident["events"]
    event_types = [e["event_type"] for e in events]

    scores = {
        "Payment Fraud": 0,
        "Account Takeover": 0,
        "API Abuse": 0,
        "Wallet Fraud": 0,
        "Merchant Fraud": 0,
    }

    # Count event types
    failed_logins = event_types.count("failed_login")
    payments = event_types.count("payment")
    api_calls = event_types.count("api_call")
    wallet_transfers = event_types.count("wallet_transfer")
    kyc_updates = event_types.count("kyc_update")
    logins = event_types.count("login")

    # High-value payments
    high_value = sum(1 for e in events if (e.get("amount") or 0) > 5000)

    # Merchant concentration
    merchants = [e.get("merchant_id") for e in events if e.get("merchant_id")]
    unique_users = set(e["user_id"] for e in events)

    # Payment Fraud: rapid or high-value payments
    if payments >= 2 and high_value >= 1:
        scores["Payment Fraud"] += 3
    if payments >= 1 and high_value >= 1:
        scores["Payment Fraud"] += 1

    # Account Takeover: failed logins → login from new device → sensitive action
    if failed_logins >= 2:
        scores["Account Takeover"] += 2
    if failed_logins >= 1 and (kyc_updates >= 1 or high_value >= 1):
        scores["Account Takeover"] += 3
    if logins >= 1 and kyc_updates >= 1:
        scores["Account Takeover"] += 2

    # API Abuse: many API calls in short window
    if api_calls >= 5:
        scores["API Abuse"] += 4
    elif api_calls >= 3:
        scores["API Abuse"] += 2

    # Wallet Fraud: multiple wallet transfers with escalating amounts
    if wallet_transfers >= 3:
        amounts = [e.get("amount", 0) for e in events if e["event_type"] == "wallet_transfer"]
        if amounts and amounts[-1] > amounts[0]:
            scores["Wallet Fraud"] += 4
        else:
            scores["Wallet Fraud"] += 2
    elif wallet_transfers >= 1 and high_value >= 1:
        scores["Wallet Fraud"] += 2

    # Merchant Fraud: same merchant receiving payments from multiple users
    if merchants and len(unique_users) > 1:
        from collections import Counter
        mc = Counter(merchants)
        top_merchant, top_count = mc.most_common(1)[0]
        if top_count >= 3 and len(unique_users) >= 2:
            scores["Merchant Fraud"] += 6
        elif top_count >= 2 and len(unique_users) >= 2:
            scores["Merchant Fraud"] += 4

    # Pick the top classification
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        best = "Unclassified"

    incident["fraud_type"] = best
    incident["classification_scores"] = scores
    return incident
