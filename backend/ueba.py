"""
Nexus AI — User & Entity Behavior Analytics (UEBA)
Builds per-user behavioural profiles and flags deviations.
"""

import pandas as pd
import numpy as np
import json
import os

BASELINE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "baselines.json")

def _load_baselines() -> dict:
    if os.path.exists(BASELINE_PATH):
        try:
            with open(BASELINE_PATH, "r") as f:
                data = json.load(f)
                # Convert list back to set for common_devices/ips
                for uid, p in data.items():
                    p["common_devices"] = set(p["common_devices"])
                    p["common_ips"] = set(p["common_ips"])
                return data
        except Exception:
            pass
    return {}

def _save_baselines(profiles: dict):
    # Convert sets to lists and numpy types to float/int before saving
    serializable = {}
    for uid, p in profiles.items():
        copy = p.copy()
        copy["common_devices"] = list(copy["common_devices"])
        copy["common_ips"] = list(copy["common_ips"])
        copy["avg_amount"] = float(copy["avg_amount"])
        copy["std_amount"] = float(copy["std_amount"])
        copy["avg_hour"] = float(copy["avg_hour"])
        copy["total_events"] = int(copy["total_events"])
        
        # event counts values might be numpy integers
        copy["event_counts"] = {k: int(v) for k, v in copy.get("event_counts", {}).items()}
        
        serializable[uid] = copy
    try:
        os.makedirs(os.path.dirname(BASELINE_PATH), exist_ok=True)
        with open(BASELINE_PATH, "w") as f:
            json.dump(serializable, f, indent=2)
    except Exception as e:
        print(f"Error saving baselines: {e}")

def _build_profiles(df: pd.DataFrame) -> dict:
    """Build a baseline profile for each user, merging with persistent storage."""
    profiles = _load_baselines()
    
    for user_id, group in df.groupby("user_id"):
        user_id = str(user_id)
        existing = profiles.get(user_id)
        
        avg_amount = group["amount"].mean()
        std_amount = group["amount"].std() if len(group) > 1 else 0.0
        devices = set(group["device_id"].unique())
        ips = set(group["ip_address"].unique())
        avg_hour = group["timestamp"].dt.hour.mean()
        counts = group["event_type"].value_counts().to_dict()
        total = len(group)
        
        if existing:
            # Weighted average merge
            e_tot = existing["total_events"]
            t_tot = e_tot + total
            
            w1 = e_tot / t_tot
            w2 = total / t_tot
            
            merged = {
                "avg_amount": (existing["avg_amount"] * w1) + (avg_amount * w2),
                "std_amount": max(existing["std_amount"], std_amount),  # Simplification
                "common_devices": existing["common_devices"].union(devices),
                "common_ips": existing["common_ips"].union(ips),
                "avg_hour": (existing["avg_hour"] * w1) + (avg_hour * w2),
                "event_counts": existing.get("event_counts", {}).copy(),
                "total_events": t_tot
            }
            # Merge event counts
            for etype, count in counts.items():
                merged["event_counts"][etype] = merged["event_counts"].get(etype, 0) + count
                
            profiles[user_id] = merged
        else:
            profiles[user_id] = {
                "avg_amount": avg_amount,
                "std_amount": std_amount,
                "common_devices": devices,
                "common_ips": ips,
                "avg_hour": avg_hour,
                "event_counts": counts,
                "total_events": total,
            }
            
    _save_baselines(profiles)
    return profiles


def get_user_profile(user_id: str) -> dict:
    """Retrieve baseline profile for a single user."""
    profiles = _load_baselines()
    return profiles.get(str(user_id), {})

def analyze_behavior(df: pd.DataFrame) -> pd.DataFrame:
    """Score each event for behavioural deviation and add explanations."""
    df = df.copy()
    profiles = _build_profiles(df)

    behavior_scores = []
    behavior_flags = []

    for _, row in df.iterrows():
        score = 0.0
        flags = []
        profile = profiles.get(row["user_id"])
        if profile is None:
            behavior_scores.append(0.5)
            behavior_flags.append(["Unknown user profile"])
            continue

        # New device detection
        if row["device_id"] not in profile["common_devices"] or len(profile["common_devices"]) > 1:
            first_seen = df[
                (df["user_id"] == row["user_id"]) & (df["device_id"] == row["device_id"])
            ]
            if len(first_seen) == 1:
                score += 0.3
                flags.append(f"New device {row['device_id']} (+0.3)")

        # Unusual transaction amount
        if row["amount"] > 0 and profile["std_amount"] > 0:
            z = abs(row["amount"] - profile["avg_amount"]) / (profile["std_amount"] + 1e-6)
            if z > 2.0:
                bump = min(0.3, z * 0.05)
                score += bump
                flags.append(f"Abnormal amount ₹{row['amount']:,.0f} (z={z:.1f}) (+{bump:.2f})")
        elif row["amount"] > 10000:
            score += 0.25
            flags.append(f"High-value transaction ₹{row['amount']:,.0f} (+0.25)")

        # Unusual hour
        hour = row["timestamp"].hour
        if abs(hour - profile["avg_hour"]) > 6:
            score += 0.15
            flags.append(f"Unusual hour {hour}:00 (+0.15)")

        # Rare event type for user
        event = row["event_type"]
        if event not in profile["event_counts"]:
            score += 0.2
            flags.append(f"Rare event type '{event}' for user (+0.2)")

        behavior_scores.append(min(score, 1.0))
        behavior_flags.append(flags if flags else ["Normal behavior"])

    df["behavior_score"] = behavior_scores
    df["behavior_flags"] = behavior_flags
    return df
