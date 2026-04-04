"""
Fixed Playbook Generator with Fallback
Handles both Ollama and Rule-based fallback for production deployment
"""

import os
import requests
import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class PlaybookGenerator:
    def __init__(self):
        self.ollama_enabled = self._check_ollama()
        self.ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.rules = self._load_rules()
        
        if self.ollama_enabled:
            logger.info("✅ Ollama detected - AI playbooks enabled")
        else:
            logger.warning("⚠️ Ollama not available - Using rule-based playbooks")
    
    def _check_ollama(self) -> bool:
        """Check if Ollama is available"""
        try:
            response = requests.get(
                f"{os.getenv('OLLAMA_URL', 'http://localhost:11434')}/api/tags",
                timeout=2
            )
            return response.status_code == 200
        except Exception as e:
            logger.debug(f"Ollama check failed: {str(e)}")
            return False
    
    def _load_rules(self) -> Dict:
        """Rule-based playbook fallback"""
        return {
            "upi_fraud": {
                "title": "UPI/Payment Fraud Response",
                "severity": "CRITICAL",
                "steps": [
                    "🔴 IMMEDIATE (0-5 mins)",
                    "  1. Block the fraudulent account immediately",
                    "  2. Freeze all linked payment instruments",
                    "  3. Halt all outgoing transactions",
                    "",
                    "🟠 SHORT-TERM (5 mins - 2 hours)",
                    "  4. Initiate transaction reversal process",
                    "  5. Send fraud alert to customer via SMS + Email",
                    "  6. Trigger device re-verification",
                    "  7. Reset authentication tokens",
                    "",
                    "🟡 FOLLOW-UP (2-24 hours)",
                    "  8. Conduct KYC re-verification",
                    "  9. Review account for insider involvement",
                    "  10. Prepare incident report",
                    "",
                    "💡 PREVENTION",
                    "  • Implement multi-factor authentication",
                    "  • Monitor for similar patterns",
                    "  • Add geographic restrictions if needed"
                ]
            },
            "account_takeover": {
                "title": "Account Takeover Response",
                "severity": "CRITICAL",
                "steps": [
                    "🔴 IMMEDIATE (0-5 mins)",
                    "  1. Force logout all active sessions",
                    "  2. Temporarily disable account access",
                    "  3. Invalidate all active tokens",
                    "",
                    "🟠 SHORT-TERM (5 mins - 2 hours)",
                    "  4. Initiate password reset flow",
                    "  5. Verify 2FA setup",
                    "  6. Alert customer via all contact methods",
                    "  7. Quarantine account for 24h security review",
                    "",
                    "🟡 FOLLOW-UP (2-24 hours)",
                    "  8. Review recent transactions for fraud",
                    "  9. Contact user via phone for verification",
                    "  10. Offer credit monitoring if needed",
                    "",
                    "💡 PREVENTION",
                    "  • Implement device fingerprinting",
                    "  • Add geographic anomaly detection",
                    "  • Require re-authentication for sensitive changes"
                ]
            },
            "api_abuse": {
                "title": "API Abuse & Rate Limiting Response",
                "severity": "HIGH",
                "steps": [
                    "🔴 IMMEDIATE (0-5 mins)",
                    "  1. Rate limit the IP address (block further requests)",
                    "  2. Invalidate potentially compromised API keys",
                    "  3. Log detailed access patterns",
                    "",
                    "🟠 SHORT-TERM (5 mins - 2 hours)",
                    "  4. Require API key re-authentication",
                    "  5. Analyze request patterns for attack vectors",
                    "  6. Alert API abuse monitoring team",
                    "  7. Prepare technical incident details",
                    "",
                    "🟡 FOLLOW-UP (2-24 hours)",
                    "  8. Contact API client for verification",
                    "  9. Review for compliance violations",
                    "  10. Update rate limiting rules if needed",
                    "",
                    "💡 PREVENTION",
                    "  • Implement CAPTCHA for suspicious patterns",
                    "  • Add request signature verification",
                    "  • Implement progressive rate limiting"
                ]
            },
            "wallet_fraud": {
                "title": "Wallet Fraud Response",
                "severity": "CRITICAL",
                "steps": [
                    "🔴 IMMEDIATE (0-5 mins)",
                    "  1. Suspend all wallet transactions",
                    "  2. Freeze wallet balance temporarily",
                    "  3. Prevent any outgoing transfers",
                    "",
                    "🟠 SHORT-TERM (5 mins - 2 hours)",
                    "  4. Initiate manual fraud review process",
                    "  5. Contact customer immediately",
                    "  6. Verify device fingerprints",
                    "  7. Check transaction destinations",
                    "",
                    "🟡 FOLLOW-UP (2-24 hours)",
                    "  8. Process refund if fraud confirmed",
                    "  9. Update KYC records",
                    "  10. Monitor for recovery fraud",
                    "",
                    "💡 PREVENTION",
                    "  • Implement velocity checks",
                    "  • Add beneficiary whitelist feature",
                    "  • Require OTP for large transfers"
                ]
            },
            "merchant_fraud": {
                "title": "Merchant Fraud Response",
                "severity": "HIGH",
                "steps": [
                    "🔴 IMMEDIATE (0-5 mins)",
                    "  1. Flag merchant account for review",
                    "  2. Disable merchant settlement temporarily",
                    "  3. Investigate payment patterns",
                    "",
                    "🟠 SHORT-TERM (5 mins - 2 hours)",
                    "  4. Contact merchant for verification",
                    "  5. Review onboarding documentation",
                    "  6. Analyze customer complaints",
                    "  7. Check for duplicate accounts",
                    "",
                    "🟡 FOLLOW-UP (2-24 hours)",
                    "  8. Coordinate with payment gateways",
                    "  9. Prepare regulatory report",
                    "  10. Update merchant blacklist if needed",
                    "",
                    "💡 PREVENTION",
                    "  • Implement merchant velocity checks",
                    "  • Add business verification layer",
                    "  • Monitor for account cloning patterns"
                ]
            }
        }
    
    def generate_with_ollama(self, context: Dict) -> Optional[str]:
        """Generate playbook using Ollama LLM"""
        try:
            fraud_type = context.get('fraud_type', 'Unknown')
            risk_score = context.get('risk_score', 0)
            details = context.get('details', {})
            
            prompt = f"You are a senior cybersecurity incident response specialist.\n\nBased on this fraud detection:\n- Fraud Type: {fraud_type}\n- Risk Score: {risk_score:.2f}/1.0\n- Additional Context: {str(details)[:500]}\n\nGenerate a CONCISE incident response playbook with:\n1. Immediate actions (next 5 minutes) - numbered list\n2. Short-term response (5 mins to 2 hours) - numbered list\n3. Follow-up actions (2-24 hours) - numbered list\n4. Prevention measures - bullet list\n\nFormat as clear, actionable steps. Be specific and practical."
            
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": os.getenv("OLLAMA_MODEL", "mistral"),
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": 500
                    }
                },
                timeout=30
            )
            
            if response.status_code == 200:
                playbook = response.json().get("response", "")
                logger.info(f"Generated AI playbook for {fraud_type}")
                return playbook
            else:
                logger.warning(f"Ollama returned status {response.status_code}")
                return None
        except requests.exceptions.Timeout:
            logger.warning("Ollama request timeout - falling back to rules")
            return None
        except Exception as e:
            logger.warning(f"Ollama error: {str(e)} - using rules fallback")
            return None
    
    def generate_with_rules(self, fraud_type: str) -> str:
        """Generate playbook using predefined rules"""
        fraud_type = fraud_type.lower().strip()
        
        # Find matching playbook
        playbook_data = None
        for key, value in self.rules.items():
            if key in fraud_type or fraud_type in key:
                playbook_data = value
                break
        
        # Default if no match
        if not playbook_data:
            playbook_data = self.rules.get("upi_fraud")
        
        steps_text = "\n".join(playbook_data['steps'])
        
        return f"# 🛡️ {playbook_data['title']}\n**Severity Level:** {playbook_data['severity']}\n**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}\n**Escalation Path:** Fraud Team → Security Officer → Compliance Manager\n\n---\n\n## Response Timeline\n\n{steps_text}\n\n---\n\n## Communication Plan\n- **Customer:** Immediate notification via SMS + Email + In-app\n- **Compliance:** File incident report within 24 hours\n- **Management:** Escalate to CSO if loss > ₹100,000\n\n## Reference Links\n- MITRE ATT&CK Framework: https://attack.mitre.org\n- RBI Cyber Security Framework: https://www.rbi.org.in/scripts/BS_ViewMasDirections.aspx?id=11640\n- Data Protection: Refer to your DLP policies\n\n---\n\n*This playbook was generated using rule-based templates.*\n*For AI-optimized responses, ensure Ollama is running and configured.*"
    
    def generate(self, context: Dict = None) -> str:
        """
        Generate playbook with automatic fallback
        """
        if context is None:
            context = {
                "fraud_type": "upi_fraud",
                "risk_score": 0.0,
                "details": {}
            }
        
        fraud_type = context.get("fraud_type", "unknown")
        
        # Try Ollama first if available
        if self.ollama_enabled:
            playbook = self.generate_with_ollama(context)
            if playbook:
                return playbook
        
        # Fallback to rules
        logger.info(f"Using rule-based playbook for {fraud_type}")
        return self.generate_with_rules(fraud_type)


# Singleton instance
_generator = None

def get_generator() -> PlaybookGenerator:
    """Get or create PlaybookGenerator instance"""
    global _generator
    if _generator is None:
        _generator = PlaybookGenerator()
    return _generator


def generate_playbook(incident: dict = None) -> dict:
    """Main function for playbook generation"""
    if incident is None:
        incident = {
            "fraud_type": "upi_fraud",
            "risk_score": 0.0,
            "details": {}
        }
    
    generator = get_generator()
    playbook_content = generator.generate(incident)
    
    # Enrich the incident object with the playbook content
    incident["playbook"] = {
        "source": "ollama" if generator.ollama_enabled else "rule-based-fallback",
        "content": playbook_content
    }
    
    return incident


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Test cases
    test_cases = [
        {
            "fraud_type": "upi_fraud",
            "risk_score": 0.95,
            "details": {"amount": 50000, "merchant": "MER_001"}
        }
    ]
    
    for test in test_cases:
        print(f"\nTesting: {test['fraud_type']}")
        playbook = generate_playbook(test)
        print(playbook)
