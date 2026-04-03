"""
Nexus AI — Timeline Reconstruction
Builds a human-readable attack chain timeline from incident events.
"""

import pandas as pd


def build_timeline(incident: dict) -> dict:
    """Sort events chronologically and generate a readable timeline."""
    events = incident["events"]

    # Parse timestamps and sort
    for e in events:
        if isinstance(e["timestamp"], str):
            e["timestamp"] = pd.Timestamp(e["timestamp"])

    sorted_events = sorted(events, key=lambda e: e["timestamp"])

    timeline = []
    for e in sorted_events:
        ts = e["timestamp"]
        if isinstance(ts, pd.Timestamp):
            time_str = ts.strftime("%H:%M:%S")
        else:
            time_str = str(ts)

        amount_str = f" — ₹{e['amount']:,.0f}" if e.get("amount") and e["amount"] > 0 else ""
        merchant_str = f" [merchant: {e['merchant_id']}]" if e.get("merchant_id") else ""
        device_str = f" (device: {e['device_id']})" if e.get("device_id") else ""

        entry = (
            f"{time_str} → {e['event_type'].upper()} by {e['user_id']}"
            f" from {e['ip_address']}{device_str}"
            f"{amount_str}{merchant_str}"
            f" [{e['status']}]"
        )
        timeline.append(entry)

    incident["timeline"] = timeline
    return incident
