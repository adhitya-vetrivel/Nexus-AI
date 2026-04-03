"""
Nexus AI — Threat Intelligence Module
Checks events against an offline database of known Indicators of Compromise (IoCs).
"""

import os
import json

INTEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "threat_intel.json")

# Default offline intelligence dataset
DEFAULT_INTEL = {
    "malicious_ips": [
        "10.0.0.55",   # Known brute force origin in our sample
        "198.51.100.23",
        "203.0.113.44"
    ],
    "sanctioned_merchants": [
        "MER_300",     # Used in merchant fraud sample
        "MER_999"
    ],
    "compromised_devices": [
        "DEV_Z99"
    ]
}

def _load_intel() -> dict:
    """Load the local threat intelligence feed."""
    if not os.path.exists(INTEL_PATH):
        try:
            os.makedirs(os.path.dirname(INTEL_PATH), exist_ok=True)
            with open(INTEL_PATH, "w") as f:
                json.dump(DEFAULT_INTEL, f, indent=2)
            return DEFAULT_INTEL
        except Exception:
            return DEFAULT_INTEL
            
    with open(INTEL_PATH, "r") as f:
        return json.load(f)

def check_ioc_matches(events: list[dict]) -> list[str]:
    """
    Check a list of events against the threat intelligence feed.
    Returns a list of match explanations if any.
    """
    intel = _load_intel()
    matches = []
    
    bad_ips = set(intel.get("malicious_ips", []))
    bad_merchants = set(intel.get("sanctioned_merchants", []))
    bad_devices = set(intel.get("compromised_devices", []))
    
    for e in events:
        ip = e.get("ip_address")
        if ip and ip in bad_ips:
            matches.append(f"Threat Intel Match: Malicious IP ({ip})")
            
        merchant = e.get("merchant_id")
        if merchant and merchant in bad_merchants:
            matches.append(f"Threat Intel Match: Sanctioned Merchant ({merchant})")
            
        device = e.get("device_id")
        if device and device in bad_devices:
            matches.append(f"Threat Intel Match: Compromised Device ({device})")
            
    # Deduplicate matches
    return list(set(matches))
