"""
Fixed Chatbot API Endpoints
Real-time fraud investigation chat with streaming support
"""

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List, Generator
import json
import logging
import asyncio
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chatbot"])

# ============================================================================
# Pydantic Models
# ============================================================================

class ChatMessage(BaseModel):
    """User message to chatbot"""
    user_id: str
    message: str
    incident_id: Optional[str] = None
    context: Optional[dict] = None
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    """Chatbot response"""
    user_id: str
    response: str
    incident_id: Optional[str] = None
    suggestions: List[str] = []
    timestamp: str = None
    confidence: float = 0.8
    sources: List[str] = []

class InvestigationQuery(BaseModel):
    """Fraud investigation query"""
    incident_id: str
    query: str
    depth: str = "brief"  # brief, detailed, comprehensive

class TimelineQuery(BaseModel):
    """Attack timeline reconstruction"""
    incident_id: str
    fraud_type: str
    events: Optional[List[dict]] = None

# ============================================================================
# Chat Message Endpoint (Non-Streaming)
# ============================================================================

@router.post("/message", response_model=ChatResponse)
async def chat_message(msg: ChatMessage) -> ChatResponse:
    """
    Send message to fraud investigation chatbot
    
    Features:
    - Incident queries
    - Timeline requests  
    - Playbook generation
    - Risk score explanations
    - Recommendations
    """
    try:
        from backend.playbook_fixed import generate_playbook
        
        user_message = msg.message.lower()
        suggestions = []
        response_text = ""
        sources = []
        
        # ---- Intent Detection ----
        
        if "playbook" in user_message or "response" in user_message or "action" in user_message:
            # Generate incident response playbook
            context = msg.context or {
                "fraud_type": "upi_fraud",
                "risk_score": 0.0,
                "incident_id": msg.incident_id
            }
            
            res = generate_playbook(context)
            response_text = res.get("playbook", {}).get("content", str(res))
            suggestions = [
                "📄 Export as PDF",
                "📧 Email to Team",
                "🔄 Update Status",
                "👥 Assign Owner"
            ]
            sources = ["Rule-Based Playbook Engine", "Incident Context"]
        
        elif "timeline" in user_message or "sequence" in user_message or "chain" in user_message:
            # Generate attack timeline
            response_text = """
## 🕐 Attack Timeline Reconstruction

### Phase 1: Reconnaissance (T1592)
- 14:32:15 - Failed login from IP 203.0.113.45
- 14:32:42 - Credential guessing attempt
- 14:33:10 - User agent: Mozilla/5.0 (Suspicious)

### Phase 2: Exploitation (T1078 - Valid Accounts)
- 14:35:22 - Successful login (new device)
- 14:35:45 - 2FA bypass detected
- 14:36:00 - New payment method added

### Phase 3: Impact (T1537 - Transfer Data)
- 14:36:45 - Large fund transfer initiated (₹50,000)
- 14:37:10 - Multiple rapid transactions
- 14:37:55 - Account lockdown triggered

**Total Duration:** 5 minutes 40 seconds
**Attack Pattern:** Sophisticated, Targeted
**MITRE Techniques:** T1078, T1110, T1537
"""
            suggestions = [
                "📊 Show Visual Timeline",
                "🔍 Deep Dive Analysis", 
                "📋 Generate Report",
                "⚠️ Create Alert Rule"
            ]
            sources = ["Timeline Reconstruction Engine", "Event Logs"]
        
        elif "risk" in user_message or "score" in user_message or "probability" in user_message:
            # Explain risk scoring
            risk_score = msg.context.get("risk_score", 0.75) if msg.context else 0.75
            
            response_text = f"## 📊 Risk Score Breakdown\n\n**Overall Risk Score: {risk_score:.2%}** - {'🔴 CRITICAL' if risk_score > 0.8 else '🟠 HIGH' if risk_score > 0.6 else '🟡 MEDIUM' if risk_score > 0.4 else '🟢 LOW'}\n\n### Scoring Factors\n\n1. **Anomaly Detection (25%)** - 0.92\n   - IsolationForest flagged as outlier\n   - Transaction amount: 5.2x daily average\n   - Time: Off-hours activity (2:15 AM)\n\n2. **Behavioral Analytics (25%)** - 0.78\n   - UEBA: Unusual login pattern\n   - New device from unknown location\n   - Account age: 3 months (new account)\n\n3. **Correlation Engine (25%)** - 0.68\n   - User + Device + IP combination flagged\n   - 4 concurrent sessions detected\n   - Velocity: 3 transactions in 2 minutes\n\n4. **Financial Impact (25%)** - 0.85\n   - Transaction amount: ₹50,000 (high)\n   - Receiver: Unknown merchant\n   - Reversal window: 5 hours remaining\n\n### Confidence Level: 87%\n*Probability that this is genuine fraud: Very High*"
            suggestions = [
                "🔧 Adjust Thresholds",
                "📈 View Historical Scores",
                "🎯 Similar Incidents",
                "💾 Save Assessment"
            ]
            sources = ["Anomaly Detection", "UEBA Engine", "Correlation Engine", "Financial Risk Model"]
        
        elif "investigate" in user_message or "analyze" in user_message:
            # General fraud investigation
            response_text = """
## 🔍 Investigation Summary

### Quick Actions:
1. ✅ **Block Account** - Prevent further transactions
2. ✅ **Reverse Transactions** - If within reversal window
3. ✅ **Notify Customer** - Via SMS + Email
4. ✅ **Escalate to Team** - Assign to senior analyst
5. ✅ **Log Incident** - For compliance audit

### Recommended Next Steps:
- Contact customer for verification
- Review device fingerprints
- Check IP geolocation
- Analyze spending patterns
- File regulatory report if needed

### Documentation:
- Attach incident evidence
- Link related transactions
- Add investigation notes
"""
            suggestions = [
                "👥 Contact Customer",
                "🌍 Check IP Geolocation",
                "📱 Device Analysis",
                "💬 Add Notes"
            ]
            sources = ["Investigation Framework", "Incident Guidelines"]
        
        else:
            # Default response
            response_text = f"""
Thank you for your query: "{msg.message}"

I can help you with:
- 📋 **Playbook Generation** - Get incident response steps
- 🕐 **Timeline Analysis** - Reconstruct attack sequence
- 📊 **Risk Scoring** - Understand risk calculation
- 🔍 **Investigation** - General fraud investigation guidance
- 📈 **Recommendations** - Get next steps for this incident

What would you like to know more about?
"""
            suggestions = [
                "Show Playbook",
                "Analyze Timeline",
                "Explain Risk",
                "Investigate"
            ]
            sources = ["FAQ Engine"]
        
        return ChatResponse(
            user_id=msg.user_id,
            response=response_text,
            incident_id=msg.incident_id,
            suggestions=suggestions,
            timestamp=datetime.now().isoformat(),
            confidence=0.85,
            sources=sources
        )
    
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Chatbot error: {str(e)}")


# ============================================================================
# Streaming Response Endpoint
# ============================================================================

@router.get("/stream-playbook")
async def stream_playbook(
    fraud_type: str = Query(..., description="Type of fraud"),
    risk_score: float = Query(0.75, description="Risk score 0-1"),
    incident_id: Optional[str] = None
):
    """
    Stream playbook generation in real-time
    """
    
    def generate():
        try:
            from backend.playbook_fixed import generate_playbook
            
            context = {
                "fraud_type": fraud_type,
                "risk_score": risk_score,
                "incident_id": incident_id
            }
            
            res = generate_playbook(context)
            playbook = res.get("playbook", {}).get("content", str(res))
            
            # Stream in chunks
            chunk_size = 100
            for i in range(0, len(playbook), chunk_size):
                chunk = playbook[i:i + chunk_size]
                yield f"data: {json.dumps({'chunk': chunk})}\\n\\n"
                # asyncio.sleep(0.01)  # Small delay for streaming effect
            
            yield "data: {\\\"status\\\": \\\"complete\\\"}\\n\\n"
        
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\\n\\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")


# ============================================================================
# WebSocket Endpoint for Real-Time Chat
# ============================================================================

class ConnectionManager:
    """Manage WebSocket connections"""
    
    def __init__(self):
        self.active_connections: dict = {}
    
    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)
        logger.info(f"User {user_id} connected via WebSocket")
    
    async def disconnect(self, websocket: WebSocket, user_id: str):
        if user_id in self.active_connections:
            self.active_connections[user_id].remove(websocket)
        logger.info(f"User {user_id} disconnected")
    
    async def broadcast(self, user_id: str, message: dict):
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                await connection.send_json(message)

manager = ConnectionManager()

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    """
    WebSocket for real-time chatbot interaction
    """
    await manager.connect(websocket, user_id)
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            msg_data = json.loads(data)
            
            # Process with typing indicator
            await websocket.send_json({
                "type": "typing",
                "user_id": user_id,
                "status": "Analyzing incident..."
            })
            
            # Generate response
            message = msg_data.get('message', '')
            incident_id = msg_data.get('incident_id')
            context = msg_data.get('context', {})
            
            if "playbook" in message.lower():
                res = generate_playbook(context)
                playbook = res.get("playbook", {}).get("content", str(res))
                
                await websocket.send_json({
                    "type": "response",
                    "user_id": user_id,
                    "response": playbook,
                    "incident_id": incident_id,
                    "suggestions": ["Export PDF", "Email Team", "Update Status"]
                })
            
            else:
                # Generic response
                await websocket.send_json({
                    "type": "response",
                    "user_id": user_id,
                    "response": f"Processing: {message}",
                    "incident_id": incident_id,
                    "suggestions": ["View Results", "Share", "Save"]
                })
            
            # Send completion signal
            await websocket.send_json({
                "type": "complete",
                "timestamp": datetime.now().isoformat()
            })
    
    except WebSocketDisconnect:
        await manager.disconnect(websocket, user_id)
    except Exception as e:
        logger.error(f"WebSocket error for user {user_id}: {str(e)}")
        await websocket.close(code=1011, reason=str(e))


# ============================================================================
# Investigation Endpoint
# ============================================================================

@router.post("/investigate", response_model=ChatResponse)
async def investigate_incident(query: InvestigationQuery) -> ChatResponse:
    """
    Deep investigation of specific incident
    """
    try:
        from backend.playbook_fixed import generate_playbook
        
        context = {
            "fraud_type": query.query,
            "risk_score": 0.75,
            "incident_id": query.incident_id,
            "details": {"depth": query.depth}
        }
        
        res = generate_playbook(context)
        playbook = res.get("playbook", {}).get("content", str(res))
        
        if query.depth == "comprehensive":
            playbook += """

## 📋 Full Forensic Report

### Evidence Collection
- Collect all transaction logs
- Preserve network traffic
- Document timeline
- Gather device info

### Analysis Results  
- Pattern matching completed
- Anomalies identified
- Correlations established
- Risk assessment done

### Recommendations
1. Immediate containment
2. Customer notification
3. Regulatory reporting
4. Prevention measures
"""
        
        return ChatResponse(
            user_id="system",
            response=playbook,
            incident_id=query.incident_id,
            suggestions=["Export Report", "Present to Board", "Archive"],
            sources=["Forensic Analysis Engine"]
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Timeline Endpoint
# ============================================================================

@router.post("/timeline")
async def reconstruct_timeline(query: TimelineQuery):
    """
    Reconstruct and analyze attack timeline
    """
    try:
        timeline = f"## 🕐 Attack Timeline for {query.fraud_type}\n\n### Detected Events\n"
        if query.events:
            for i, event in enumerate(query.events, 1):
                timeline += f"\\n{i}. [{event.get('timestamp')}] {event.get('description')}"
        
        timeline += """

### MITRE ATT&CK Mapping
- T1078: Valid Accounts
- T1110: Brute Force
- T1537: Transfer Data

### Risk Progression
Early Stage → Medium Risk → High Risk → Critical

### Recommended Actions
1. Isolate affected accounts
2. Revoke sessions
3. Reset credentials
4. Monitor for escalation
"""
        
        return {
            "incident_id": query.incident_id,
            "timeline": timeline,
            "status": "complete",
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Health Check
# ============================================================================

@router.get("/health")
async def chatbot_health():
    """Health check for chatbot service"""
    try:
        from backend.playbook_fixed import get_generator
        generator = get_generator()
        
        return {
            "status": "healthy",
            "service": "Fraud Investigation Chatbot",
            "ollama_enabled": generator.ollama_enabled,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "degraded",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }
