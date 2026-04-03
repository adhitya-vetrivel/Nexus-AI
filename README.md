# 🛡️ Nexus AI — Autonomous Fraud & Incident Response Platform

> **Antigravity Hackathon** — Fully offline AI-powered fraud detection and autonomous incident response for digital payments.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![Ollama](https://img.shields.io/badge/Ollama-Local%20AI-purple)

---

## 🏗️ Architecture

```
[FinTech Logs]
     ↓
[Ingestion & Normalization]
     ↓
[Anomaly Detection (PyOD IsolationForest)]
     ↓
[Behavioral Analytics (UEBA)]
     ↓
[Correlation Engine (user/device/IP + 5-min window)]
     ↓
[Fraud Risk Scoring (weighted composite)]
     ↓
[Fraud Classification]
     ↓
[MITRE ATT&CK Mapping]
     ↓
[Timeline Reconstruction]
     ↓
[AI Playbook Agent (Ollama LLM)]
     ↓
[Streamlit Dashboard]
```

## 💳 Fraud Use Cases

| Use Case | Detection Method |
|---|---|
| UPI/Payment Fraud | Rapid transfers, high-value transactions |
| Account Takeover | Failed logins → new device → sensitive action |
| API Abuse | High request frequency from single IP |
| Wallet Fraud | Escalating transfer amounts |
| Merchant Fraud | Multiple users paying same merchant abnormally |

## 📁 Project Structure

```
nexus_ai/
├── backend/
│   ├── main.py            # FastAPI server
│   ├── ingestion.py       # Log normalization
│   ├── anomaly.py         # IsolationForest anomaly detection
│   ├── ueba.py            # Behavioral analytics
│   ├── correlation.py     # Event correlation engine
│   ├── scoring.py         # Fraud risk scoring
│   ├── classification.py  # Fraud type classification
│   ├── mitre.py           # MITRE ATT&CK mapping
│   ├── timeline.py        # Attack chain timeline
│   ├── playbook.py        # LLM playbook generator
│   └── agent.py           # Pipeline orchestrator
├── frontend/
│   └── app.py             # Streamlit dashboard
├── data/
│   └── sample_logs.json   # Sample FinTech logs
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### 1. Install dependencies

```bash
cd nexus_ai
pip install -r requirements.txt
```

### 2. (Optional) Set up Ollama for AI playbooks

```bash
ollama pull mistral
```

> Without Ollama, the system uses a rule-based playbook fallback — no AI is required to run.

### 3. Start the backend

```bash
cd nexus_ai
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Start the dashboard

```bash
cd nexus_ai
streamlit run frontend/app.py
```

### 5. Analyze

- Open the Streamlit dashboard (default: `http://localhost:8501`)
- Check **"Use sample data"** or upload your own JSON logs
- Click **🔍 Analyze**
- Explore incidents, timelines, MITRE mappings, and playbooks

## 📊 Input Data Format

Each log event should be a JSON object with:

```json
{
  "user_id": "USR001",
  "account_id": "ACC1001",
  "device_id": "DEV_A1",
  "ip_address": "192.168.1.10",
  "timestamp": "2026-04-03T02:00:00",
  "event_type": "payment",
  "amount": 50000,
  "merchant_id": "MER_200",
  "status": "success"
}
```

**Event types:** `login`, `payment`, `api_call`, `wallet_transfer`, `kyc_update`

## ⚖️ Risk Scoring

```
Risk Score = 0.25×anomaly + 0.25×behavior + 0.25×correlation + 0.25×financial_impact
```

Each component is normalized to `[0, 1]` with human-readable explanations.

## 🔒 Security & Privacy

- **100% offline** — no data leaves the system
- **No cloud APIs** — uses Ollama local AI
- **Transparent** — all scoring logic is open and auditable

## 📜 License

MIT — Built for the Antigravity Hackathon.
