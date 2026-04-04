"""
Nexus AI — FastAPI Backend Server
Main entry point for the incident analysis API.
"""

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import json

from backend.agent import run_analysis_pipeline
from backend.chatbot_fixed import router as chatbot_router
from backend.playbook_fixed import generate_playbook as generate_ai_playbook

app = FastAPI(
    title="Nexus AI",
    description="Autonomous Fraud & Incident Response Platform for Digital Payments",
    version="1.0.0",
)

app.include_router(chatbot_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_credentials=True,
    allow_headers=["*"],
)


@app.get("/")
def health():
    return {"status": "operational", "system": "Nexus AI v1.0"}


@app.post("/analyze")
async def analyze(logs: list[dict]):
    """
    Analyze a batch of FinTech security/transaction logs.
    Runs the full pipeline: ingestion → anomaly → UEBA → correlation →
    scoring → classification → MITRE → timeline → playbook.
    """
    result = run_analysis_pipeline(logs)
    return result


@app.post("/analyze/file")
async def analyze_file(file: UploadFile = File(...)):
    """Upload a JSON file for analysis."""
    content = await file.read()
    logs = json.loads(content)
    result = run_analysis_pipeline(logs)
    return result

from pydantic import BaseModel
import random
import os
from backend.ueba import get_user_profile

class ChatQuery(BaseModel):
    query: str
    context: dict = None

class ActionCommand(BaseModel):
    actionType: str

from backend.playbook import _call_ollama
import json

@app.post("/chat/{incident_id}")
async def chat_incident(incident_id: str, payload: ChatQuery):
    """AI analyst responding to queries about an incident using Ollama."""
    if payload.context:
        ctx = dict(payload.context)
        if "events" in ctx and isinstance(ctx["events"], list):
            ctx["events"] = f"[{len(ctx['events'])} events omitted for brevity]"
        context_str = json.dumps(ctx, indent=2)
    else:
        context_str = "No context provided."

    prompt = (
        f"You are a senior FinTech SOC AI Analyst.\n"
        f"Incident ID: {incident_id}\n"
        f"Incident Context:\n{context_str}\n\n"
        f"User Query: {payload.query}\n\n"
        f"Provide a concise, professional, and actionable response based solely on the incident context."
    )
    
    # Leverage the improved fixed generator for high-quality responses
    # Note: generate_ai_playbook now returns a dict, we need the "content"
    incident_result = generate_ai_playbook({
        "fraud_type": payload.query, 
        "risk_score": 0.5, 
        "details": payload.context,
        "incident_id": incident_id
    })
    
    reply = incident_result.get("playbook", {}).get("content", "")
    
    if not reply:
        responses = [
            f"Analyzing incident {incident_id}: The UEBA profile suggests severe deviation.",
            f"Based on the threat intelligence, the IP is associated with known botnets.",
            f"Playbook recommends immediate isolation of affected wallets."
        ]
        return {"reply": f"[MOCK AI] {random.choice(responses)} (Ollama/Rules unavailable)"}

    return {"reply": f"[AI ANALYST] {reply.strip()}"}

@app.post("/action/{incident_id}")
async def execute_action(incident_id: str, command: ActionCommand):
    """Simulate executing a playbook mitigation action."""
    return {"status": "success", "message": f"Action '{command.actionType}' executed for {incident_id}"}

@app.get("/ueba/{user_id}")
async def fetch_ueba(user_id: str):
    """Fetch UEBA baseline profile."""
    profile = get_user_profile(user_id)
    if not profile:
        profile = {
            "avg_amount": random.uniform(10, 500),
            "std_amount": random.uniform(5, 50),
            "common_devices": ["MOCK-DEVICE-ABC"],
            "common_ips": ["192.168.1.1"]
        }
    if "common_devices" in profile and isinstance(profile["common_devices"], set):
        profile["common_devices"] = list(profile["common_devices"])
    if "common_ips" in profile and isinstance(profile["common_ips"], set):
        profile["common_ips"] = list(profile["common_ips"])
    return profile

@app.get("/stream")
async def get_stream():
    """Poll for live simulated events."""
    sample_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "sample_logs.json")
    try:
        with open(sample_path) as f:
            logs = json.load(f)
            subset = random.sample(logs, min(len(logs), random.randint(1, 3)))
            result = run_analysis_pipeline(subset)
            return result
    except Exception as e:
        return {"total_events_processed": 0, "incidents_detected": 0, "incidents": []}
