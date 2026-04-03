"""
Nexus AI — Correlation Engine
Groups related events by user/device/IP within a time window into incidents.
"""

import pandas as pd
from datetime import timedelta

WINDOW_MINUTES = 5


def correlate_events(df: pd.DataFrame) -> list[dict]:
    """
    Correlate events into incident groups.
    Events are linked if they share user_id, device_id, or ip_address
    within a 5-minute sliding window.
    """
    df = df.sort_values("timestamp").reset_index(drop=True)
    visited = set()
    incidents = []

    for i, row in df.iterrows():
        if i in visited:
            continue

        # Start a new incident cluster
        cluster_indices = {i}
        queue = [i]

        while queue:
            ci = queue.pop(0)
            cr = df.iloc[ci]

            for j, other in df.iterrows():
                if j in cluster_indices:
                    continue

                # Time window check
                delta = abs((other["timestamp"] - cr["timestamp"]).total_seconds())
                if delta > WINDOW_MINUTES * 60:
                    continue

                # Entity overlap check (user, device, IP, or merchant)
                shared = (
                    other["user_id"] == cr["user_id"]
                    or other["device_id"] == cr["device_id"]
                    or other["ip_address"] == cr["ip_address"]
                    or (
                        cr.get("merchant_id") is not None
                        and cr.get("merchant_id") == other.get("merchant_id")
                    )
                )
                if shared:
                    cluster_indices.add(j)
                    queue.append(j)

        visited.update(cluster_indices)

        if len(cluster_indices) >= 2:
            cluster_df = df.iloc[sorted(cluster_indices)]
            correlation_strength = min(len(cluster_indices) / 5.0, 1.0)

            incidents.append({
                "incident_id": f"INC-{len(incidents) + 1:04d}",
                "events": cluster_df.to_dict(orient="records"),
                "users": list(cluster_df["user_id"].unique()),
                "ips": list(cluster_df["ip_address"].unique()),
                "devices": list(cluster_df["device_id"].unique()),
                "correlation_strength": round(correlation_strength, 3),
                "event_count": len(cluster_indices),
                "time_span_seconds": (
                    cluster_df["timestamp"].max() - cluster_df["timestamp"].min()
                ).total_seconds(),
            })

    return incidents
