"""
Nexus AI — Autonomous Playbook Generator
Uses Ollama local LLM to generate structured incident response playbooks.
Falls back to a rule-based generator when the LLM is unavailable.
"""

import json
import subprocess

OLLAMA_MODEL = "mistral"


def _call_ollama(prompt: str) -> str | None:
    """Call Ollama CLI and return generated text, or None on failure."""
    try:
        result = subprocess.run(
            ["ollama", "run", OLLAMA_MODEL],
            input=prompt,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except Exception:
        pass
    return None


def _build_prompt(incident: dict) -> str:
    """Build the LLM prompt from incident data."""
    fraud_type = incident.get("fraud_type", "Unknown")
    risk_score = incident.get("risk_score", 0)
    timeline = incident.get("timeline", [])
    mitre = incident.get("mitre_techniques", [])
    explanation = incident.get("risk_explanation", [])
    users = incident.get("users", [])
    ips = incident.get("ips", [])

    timeline_text = "\n".join(f"  {t}" for t in timeline[:15])
    mitre_text = "\n".join(
        f"  - {m['technique_id']}: {m['technique_name']} ({m['tactic']})"
        for m in mitre
    )
    explanation_text = "\n".join(f"  - {e}" for e in explanation)

    prompt = f"""You are a senior FinTech SOC analyst. Generate a structured incident response playbook for this fraud incident.

INCIDENT DETAILS:
- Fraud Type: {fraud_type}
- Risk Score: {risk_score}
- Affected Users: {', '.join(users)}
- Source IPs: {', '.join(ips)}

RISK EXPLANATION:
{explanation_text}

ATTACK TIMELINE:
{timeline_text}

MITRE ATT&CK TECHNIQUES:
{mitre_text}

Generate a playbook with these exact sections:
1. IMMEDIATE ACTION — what to do right now (block, isolate, etc.)
2. FRAUD CONTAINMENT — steps to stop the fraud from spreading
3. CUSTOMER PROTECTION — how to protect affected customers
4. COMPLIANCE & REPORTING — regulatory obligations (RBI, PCI-DSS)
5. PREVENTIVE MEASURES — long-term improvements

Be specific to the FinTech/banking context. Reference UPI, wallets, payment gateways as relevant.
Format each section with numbered steps."""
    return prompt


def _fallback_playbook(incident: dict) -> dict:
    """Generate a rule-based playbook when LLM is unavailable."""
    fraud_type = incident.get("fraud_type", "Unknown")
    users = ", ".join(incident.get("users", ["unknown"]))
    risk = incident.get("risk_score", 0)

    playbooks = {
        "Account Takeover": {
            "immediate_action": [
                f"Lock accounts for users: {users}",
                "Invalidate all active sessions and tokens",
                "Temporarily block the source IP addresses",
                "Trigger mandatory password reset",
            ],
            "fraud_containment": [
                "Revert any KYC/profile changes made during the incident window",
                "Freeze pending outbound transactions from affected accounts",
                "Flag linked accounts for enhanced monitoring",
            ],
            "customer_protection": [
                "Send SMS/email alert to account holders about suspicious activity",
                "Enable enhanced OTP verification for next 72 hours",
                "Provide dedicated fraud helpline number",
            ],
            "compliance_reporting": [
                "File Suspicious Activity Report (SAR) within 24 hours",
                "Notify RBI CERT-In if customer data was compromised",
                "Document incident per PCI-DSS Requirement 12.10",
            ],
            "preventive_measures": [
                "Implement device fingerprinting for login flow",
                "Add geo-velocity checks for authentication",
                "Deploy adaptive MFA for high-risk operations",
                "Review and tighten session timeout policies",
            ],
        },
        "Payment Fraud": {
            "immediate_action": [
                f"Hold all pending transactions for users: {users}",
                "Flag disputed transactions for manual review",
                "Block payment method/instrument used in fraud",
            ],
            "fraud_containment": [
                "Initiate chargeback/reversal process for fraudulent payments",
                "Temporarily reduce transaction limits on affected accounts",
                "Alert receiving merchant(s) to hold fund disbursement",
            ],
            "customer_protection": [
                "Notify affected customers of unauthorized transactions",
                "Issue provisional credit while investigation proceeds",
                "Offer account monitoring service",
            ],
            "compliance_reporting": [
                "Report to NPCI for UPI-related disputes",
                "File fraud report with cyber crime portal",
                "Maintain audit trail per RBI circular on fraud reporting",
            ],
            "preventive_measures": [
                "Implement real-time velocity checks on payment APIs",
                "Add behavioral biometrics at payment confirmation",
                "Review merchant onboarding KYC process",
                "Deploy amount-based step-up authentication",
            ],
        },
        "API Abuse": {
            "immediate_action": [
                "Rate-limit the offending IP addresses immediately",
                "Rotate exposed API keys/tokens",
                "Enable WAF rules to block anomalous traffic patterns",
            ],
            "fraud_containment": [
                "Audit all API calls from flagged sources in past 24 hours",
                "Check for data exfiltration or unauthorized account enumeration",
                "Revoke API access for compromised credentials",
            ],
            "customer_protection": [
                "Verify no customer data was exposed via API responses",
                "Notify affected users if data breach is confirmed",
            ],
            "compliance_reporting": [
                "Document the API abuse incident for compliance records",
                "Assess GDPR/data protection reporting obligations",
            ],
            "preventive_measures": [
                "Implement API gateway with adaptive rate limiting",
                "Add CAPTCHA/challenge for suspicious request patterns",
                "Deploy bot detection (browser fingerprinting, JS challenges)",
                "Review API response payloads for data minimization",
            ],
        },
        "Wallet Fraud": {
            "immediate_action": [
                f"Freeze wallet accounts for users: {users}",
                "Hold all pending wallet-to-bank transfers",
                "Block the device IDs associated with the fraud",
            ],
            "fraud_containment": [
                "Trace fund flow to identify mule wallets",
                "Set withdrawal limits to zero on flagged wallets",
                "Flag linked wallets for enhanced monitoring",
            ],
            "customer_protection": [
                "Notify wallet holders of suspicious activity",
                "Provide immediate provisional balance restoration",
                "Enable two-factor auth for all wallet operations",
            ],
            "compliance_reporting": [
                "Report to RBI under prepaid instrument guidelines",
                "File STR (Suspicious Transaction Report) with FIU-IND",
            ],
            "preventive_measures": [
                "Implement per-transaction risk scoring for wallet transfers",
                "Add cooling period for large transfers on new devices",
                "Deploy device binding for wallet authentication",
            ],
        },
        "Merchant Fraud": {
            "immediate_action": [
                "Suspend settlements to the flagged merchant(s)",
                "Block new transactions to the merchant",
                "Initiate merchant account review",
            ],
            "fraud_containment": [
                "Audit all transactions to the merchant in the past 30 days",
                "Identify and contact affected customers",
                "Hold merchant collateral/security deposit",
            ],
            "customer_protection": [
                "Process refunds for confirmed fraudulent transactions",
                "Notify affected cardholders/UPI users",
                "Remove merchant from payment network listings",
            ],
            "compliance_reporting": [
                "Report to NPCI/card networks for merchant ban listing",
                "File police complaint if amount exceeds threshold",
                "Update merchant risk database",
            ],
            "preventive_measures": [
                "Strengthen merchant onboarding verification",
                "Implement real-time merchant transaction monitoring",
                "Deploy anomaly detection for merchant-level aggregates",
                "Add velocity checks per-merchant-per-day",
            ],
        },
    }

    pb = playbooks.get(fraud_type, playbooks["Payment Fraud"])
    return pb


def generate_playbook(incident: dict) -> dict:
    """Generate an incident response playbook using LLM or fallback."""
    prompt = _build_prompt(incident)
    llm_response = _call_ollama(prompt)

    if llm_response:
        incident["playbook"] = {
            "source": "ollama-" + OLLAMA_MODEL,
            "content": llm_response,
        }
    else:
        fallback = _fallback_playbook(incident)
        incident["playbook"] = {
            "source": "rule-based-fallback",
            **fallback,
        }

    return incident
