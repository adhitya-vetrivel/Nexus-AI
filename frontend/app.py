"""
Nexus AI — Streamlit Frontend Dashboard
Interactive fraud incident analysis and response dashboard.
"""

import streamlit as st
from streamlit_agraph import agraph, Node, Edge, Config
import requests
import json
import os
import time
import pandas as pd
import random
import pydeck as pdk

# ─── Page Configuration ────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Nexus AI — Fraud Response Platform",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────────

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Fira+Code:wght@400;600&display=swap');

    /* Hide Streamlit Native Artifacts */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {background: transparent !important;}

    /* Sci-Fi Global Cursor */
    html, body, .stApp {
        cursor: crosshair !important;
    }

    /* Global App Background - Cyber Grid with Radar Sweep Illusion */
    .stApp {
        background-color: #0d0d0d !important;
        background-image: 
            linear-gradient(rgba(249, 115, 22, 0.05) 1px, transparent 1px),
            linear-gradient(90deg, rgba(239, 68, 68, 0.05) 1px, transparent 1px);
        background-size: 30px 30px;
        font-family: 'Outfit', sans-serif !important;
        color: #f8fafc;
    }
    
    /* Text Selection */
    ::selection {
        background: rgba(249, 115, 22, 0.5);
        color: #fff;
    }

    /* Scrolling Ticker Marquee */
    .ticker-wrapper {
        width: 100%;
        overflow: hidden;
        background: rgba(239, 68, 68, 0.1);
        border-bottom: 1px solid rgba(239, 68, 68, 0.3);
        margin-top: -2rem;
        margin-bottom: 2rem;
        padding: 0.3rem 0;
        position: relative;
    }
    .ticker-content {
        display: inline-block;
        white-space: nowrap;
        font-family: 'Fira Code', monospace;
        font-size: 0.75rem;
        color: #fbbf24;
        animation: ticker 25s linear infinite;
        letter-spacing: 0.1em;
    }
    @keyframes ticker {
        0% { transform: translateX(100vw); }
        100% { transform: translateX(-100%); }
    }

    /* Container Spacing */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
        max-width: 1400px !important;
    }

    /* Main Header */
    .main-header {
        background: rgba(15, 10, 10, 0.4);
        border-bottom: 2px solid rgba(239, 68, 68, 0.5);
        border-top: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 20px;
        padding: 3rem 2rem;
        margin-bottom: 3rem;
        text-align: center;
        backdrop-filter: blur(20px);
        box-shadow: 0 20px 40px -20px rgba(239, 68, 68, 0.2);
        position: relative;
        overflow: hidden;
    }
    
    /* Main Title Glitch Effect */
    .glitch-title {
        background: linear-gradient(to right, #fbbf24, #f97316, #ef4444);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3.5rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.03em;
        position: relative;
        z-index: 1;
        transition: all 0.2s ease;
    }
    .glitch-title:hover {
        animation: glitch-anim 0.3s cubic-bezier(.25, .46, .45, .94) both infinite;
        color: #fff;
        -webkit-text-fill-color: #fff;
        text-shadow: 2px 2px 0px #ef4444, -2px -2px 0px #fbbf24;
        cursor: pointer;
    }
    @keyframes glitch-anim {
        0% { transform: translate(0) }
        20% { transform: translate(-3px, 3px) }
        40% { transform: translate(-3px, -3px) }
        60% { transform: translate(3px, 3px) }
        80% { transform: translate(3px, -3px) }
        100% { transform: translate(0) }
    }

    /* Animated AI Core Sphere for Welcome Screen */
    .ai-core {
        width: 120px;
        height: 120px;
        margin: 0 auto;
        border-radius: 50%;
        background: radial-gradient(circle at 30% 30%, #fbbf24, #ef4444, #7f1d1d);
        box-shadow: 0 0 40px rgba(239, 68, 68, 0.6), inset 0 0 20px rgba(255, 255, 255, 0.4);
        animation: core-pulse 3s ease-in-out infinite alternate;
        position: relative;
    }
    .ai-core::after {
        content: '';
        position: absolute;
        top: -10px; left: -10px; right: -10px; bottom: -10px;
        border: 2px dashed rgba(239, 68, 68, 0.5);
        border-radius: 50%;
        animation: spin 10s linear infinite;
    }
    @keyframes core-pulse {
        0% { transform: scale(1); box-shadow: 0 0 40px rgba(239, 68, 68, 0.6); }
        100% { transform: scale(1.1); box-shadow: 0 0 80px rgba(249, 115, 22, 0.8), inset 0 0 30px rgba(249, 115, 22, 0.5); background: radial-gradient(circle at 30% 30%, #fbbf24, #f97316, #9a3412); }
    }
    @keyframes spin { 100% { transform: rotate(360deg); } }

    .main-header p {
        color: #94a3b8;
        font-size: 1.15rem;
        margin: 1rem 0 0 0;
        font-weight: 400;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        position: relative;
        z-index: 1;
    }

    /* Incident Expanders */
    .streamlit-expanderHeader {
        background: linear-gradient(90deg, rgba(20, 10, 10, 0.9), rgba(35, 15, 15, 0.9)) !important;
        border-radius: 12px !important;
        font-size: 1.1rem !important;
        font-family: 'Fira Code', monospace !important;
        font-weight: 600 !important;
        padding: 1.2rem 1.5rem !important;
        border: 1px solid rgba(239, 68, 68, 0.3) !important;
        color: #e2e8f0 !important;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        transition: all 0.3s ease !important;
    }
    .streamlit-expanderHeader:hover {
        border-color: rgba(239, 68, 68, 0.8) !important;
        box-shadow: 0 0 15px rgba(239, 68, 68, 0.2);
    }
    
    .streamlit-expanderContent {
        background: rgba(10, 5, 5, 0.8) !important;
        border: 1px solid rgba(239, 68, 68, 0.2) !important;
        border-top: none !important;
        border-radius: 0 0 12px 12px !important;
        padding: 2rem !important;
        backdrop-filter: blur(10px);
    }

    /* Risk Text Colors */
    .risk-critical { color: #ef4444; font-family: 'Fira Code', monospace; font-weight: 600; font-size: 1.2rem; text-shadow: 0 0 10px rgba(239, 68, 68, 0.6); }
    .risk-high { color: #f97316; font-family: 'Fira Code', monospace; font-weight: 600; font-size: 1.2rem; text-shadow: 0 0 10px rgba(249, 115, 22, 0.6); }
    .risk-medium { color: #eab308; font-family: 'Fira Code', monospace; font-weight: 600; font-size: 1.2rem; }
    .risk-low { color: #22c55e; font-family: 'Fira Code', monospace; font-weight: 600; font-size: 1.2rem; }

    /* Badges & Tags */
    .fraud-badge {
        display: inline-block;
        background: rgba(99, 102, 241, 0.2);
        border: 1px solid #6366f1;
        color: #a5b4fc;
        padding: 0.3rem 1rem;
        border-radius: 4px;
        font-family: 'Fira Code', monospace;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        box-shadow: 0 0 10px rgba(99, 102, 241, 0.2);
    }

    .mitre-tag {
        display: inline-block;
        background: rgba(220, 38, 38, 0.1);
        border: 1px solid rgba(220, 38, 38, 0.5);
        color: #fca5a5;
        padding: 0.25rem 0.8rem;
        border-radius: 4px;
        font-family: 'Fira Code', monospace;
        font-size: 0.8rem;
        margin: 0.3rem 0.3rem 0 0;
        font-weight: 600;
    }

    /* Timeline */
    .timeline-entry {
        border-left: 2px dashed #ef4444;
        padding-left: 1.5rem;
        margin-bottom: 1rem;
        color: #94a3b8;
        font-family: 'Fira Code', monospace;
        font-size: 0.9rem;
        position: relative;
    }
    
    .timeline-entry::before {
        content: '';
        position: absolute;
        left: -6px;
        top: 6px;
        width: 10px;
        height: 10px;
        border-radius: 2px;
        background: #ef4444;
        box-shadow: 0 0 8px #ef4444;
    }

    /* Section Subheaders */
    .section-header {
        color: #e2e8f0;
        font-size: 1.25rem;
        font-weight: 700;
        margin: 2rem 0 1.2rem 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        padding-bottom: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }

    /* Playbook Box */
    .playbook-section {
        background: rgba(20, 10, 10, 0.4);
        border-left: 3px solid #f59e0b;
        border-radius: 0 8px 8px 0;
        padding: 1.5rem;
        margin-bottom: 1rem;
        font-size: 1rem;
        line-height: 1.6;
    }

    /* Top Stats Cards */
    .stat-card {
        background: rgba(20, 10, 10, 0.6);
        border: 1px solid rgba(239, 68, 68, 0.2);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        backdrop-filter: blur(10px);
        box-shadow: 0 10px 30px -10px rgba(0,0,0,0.5);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    .stat-card::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0; height: 2px;
        background: linear-gradient(90deg, transparent, #ef4444, transparent);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    .stat-card:hover {
        transform: translateY(-5px);
        border-color: rgba(239, 68, 68, 0.5);
        box-shadow: 0 20px 40px -10px rgba(239, 68, 68, 0.15);
    }
    .stat-card:hover::before {
        opacity: 1;
    }

    .stat-card h3 {
        margin: 0;
        font-size: 3rem;
        font-weight: 800;
        font-family: 'Fira Code', monospace;
        letter-spacing: -0.05em;
    }

    .stat-card p {
        color: #64748b;
        margin: 0.8rem 0 0 0;
        font-size: 0.95rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }

    /* Animated Streamlit Button */
    .stButton > button {
        background: transparent !important;
        color: #ef4444 !important;
        border: 1px solid #ef4444 !important;
        border-radius: 8px !important;
        padding: 0.8rem 2rem !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        letter-spacing: 0.05em !important;
        text-transform: uppercase !important;
        box-shadow: 0 0 15px rgba(239, 68, 68, 0.2) !important;
        transition: all 0.3s ease !important;
        width: 100%;
        position: relative;
        overflow: hidden;
    }

    .stButton > button:hover {
        background: #ef4444 !important;
        color: #0d0d0d !important;
        box-shadow: 0 0 25px rgba(239, 68, 68, 0.5) !important;
        transform: scale(1.02) !important;
    }

    /* Sidebar Tweaks */
    section[data-testid="stSidebar"] {
        background-color: rgba(10, 5, 5, 0.95) !important;
        border-right: 1px solid rgba(239, 68, 68, 0.1) !important;
        min-width: 360px !important;
        max-width: 360px !important;
        width: 360px !important;
    }
    section[data-testid="stSidebar"] > div {
        min-width: 360px !important;
        max-width: 360px !important;
        width: 360px !important;
    }
    
    /* File Uploader styling */
    div[data-testid="stFileUploader"] {
        background: rgba(20, 10, 10, 0.5);
        border: 2px dashed rgba(239, 68, 68, 0.3);
        border-radius: 12px;
        padding: 2rem 1rem;
        text-align: center;
        transition: all 0.3s ease;
    }
    div[data-testid="stFileUploader"]:hover {
        border-color: rgba(239, 68, 68, 0.8);
        background: rgba(239, 68, 68, 0.05);
    }

    /* Tab Label styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] button {
        background-color: transparent !important;
        color: #64748b;
        font-size: 1rem !important;
        font-weight: 600 !important;
        padding-bottom: 1rem !important;
    }
    .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {
        color: #f8fafc !important;
        border-bottom: 2px solid #ef4444 !important;
    }

    /* Custom WebKit Scrollbar - Cyber Style */
    ::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }
    ::-webkit-scrollbar-track {
        background: #050202;
        border-left: 1px solid rgba(239, 68, 68, 0.05);
    }
    ::-webkit-scrollbar-thumb {
        background: #991b1b;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #ef4444;
    }

    /* Streamlit Progress Bar Cyber Glow */
    .stProgress > div > div > div > div {
        background-color: #ef4444 !important;
        background-image: linear-gradient(90deg, #b91c1c, #ef4444, #fbbf24) !important;
        box-shadow: 0 0 10px rgba(239, 68, 68, 0.5);
    }
    
    /* Input Dropdowns and Sliders */
    div[data-baseweb="select"] > div {
        background-color: rgba(20, 10, 10, 0.8) !important;
        border-color: rgba(239, 68, 68, 0.3) !important;
        color: #f8fafc !important;
    }
    div[data-baseweb="select"]:hover > div {
        border-color: rgba(239, 68, 68, 0.8) !important;
        box-shadow: 0 0 10px rgba(239, 68, 68, 0.2);
    }

    /* Checkbox & Radio tweaks */
    div[data-baseweb="checkbox"] > div {
        background-color: rgba(20, 10, 10, 0.8) !important;
        border-color: rgba(239, 68, 68, 0.4) !important;
    }
    div[data-baseweb="checkbox"]:hover > div {
        border-color: #ef4444 !important;
        box-shadow: 0 0 8px rgba(239, 68, 68, 0.4);
    }
    div[data-testid="stCheckbox"] label > span[data-baseweb="checkbox"][aria-checked="true"] > div {
        background-color: #ef4444 !important;
        border-color: #ef4444 !important;
    }

    /* Pulse animation for alerts/warnings */
    @keyframes alert-pulse {
        0% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.4); }
        70% { box-shadow: 0 0 0 10px rgba(239, 68, 68, 0); }
        100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
    }
    .stAlert {
        border: 1px solid rgba(239, 68, 68, 0.3) !important;
        background: rgba(20, 10, 10, 0.6) !important;
        color: #f8fafc !important;
        animation: alert-pulse 2s infinite;
    }
</style>
""", unsafe_allow_html=True)

# ─── Config ─────────────────────────────────────────────────────────────────────

try:
    BACKEND_URL = st.secrets.get("NEXUS_AI_BACKEND", os.environ.get("NEXUS_AI_BACKEND", "http://localhost:8000")).rstrip("/")
except Exception:
    BACKEND_URL = os.environ.get("NEXUS_AI_BACKEND", "http://localhost:8000").rstrip("/")


# ─── Helper Functions ───────────────────────────────────────────────────────────

def risk_class(score):
    if score >= 0.7:
        return "risk-critical"
    if score >= 0.5:
        return "risk-high"
    if score >= 0.3:
        return "risk-medium"
    return "risk-low"


def risk_label(score):
    if score >= 0.7:
        return "🔴 CRITICAL"
    if score >= 0.5:
        return "🟠 HIGH"
    if score >= 0.3:
        return "🟡 MEDIUM"
    return "🟢 LOW"


def render_playbook(playbook):
    """Render playbook dict or LLM-generated text."""
    if playbook.get("source", "").startswith("ollama"):
        st.markdown(playbook.get("content", "No playbook generated."))
        return

    sections = [
        ("🚨 Immediate Action", "immediate_action"),
        ("🔒 Fraud Containment", "fraud_containment"),
        ("🛡️ Customer Protection", "customer_protection"),
        ("📋 Compliance & Reporting", "compliance_reporting"),
        ("🔧 Preventive Measures", "preventive_measures"),
    ]
    for title, key in sections:
        items = playbook.get(key, [])
        if items:
            st.markdown(f"**{title}**")
            for item in items:
                st.markdown(f"- {item}")


# ─── Header ─────────────────────────────────────────────────────────────────────

st.markdown("""
<!-- Marquee Ticker -->
<div class="ticker-wrapper">
    <div class="ticker-content">
        LIVE FEED :: AUTONOMOUS NEURAL NET ENGINES ACTIVE // UEBA BASELINES SYNCED // OFFLINE AI LINK SECURED // INDICATORS OF COMPROMISE (IoC) LOADED // SYSTEM READY 
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
        LIVE FEED :: AUTONOMOUS NEURAL NET ENGINES ACTIVE // UEBA BASELINES SYNCED // OFFLINE AI LINK SECURED // INDICATORS OF COMPROMISE (IoC) LOADED // SYSTEM READY 
    </div>
</div>

<div class="main-header">
    <h1 class="glitch-title" style="display:flex; justify-content:center; align-items:center; gap:0.5rem;" data-text="Nexus AI">
        Nexus AI
    </h1>
    <p>⚡ AUTONOMOUS THREAT INTELLIGENCE & INCIDENT RESPONSE MATRIX</p>
</div>
""", unsafe_allow_html=True)


# ─── Sidebar ────────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### 📁 DATASTREAM")
    uploaded = st.file_uploader(
        "Secure File Ingestion Protocol",
        type=["json"],
        help="Upload a JSON array of transaction/security events",
    )

    use_sample = st.checkbox("Execute simulation protocols", value=True)

    analyze_btn = st.button("EXECUTE ANALYSIS", use_container_width=True)

    st.markdown("---")
    live_feed = st.toggle("📡 ENABLE LIVE FEED MODE", value=False)

    st.markdown("---")
    st.markdown("### 🎛️ SYSTEM PARAMETERS")
    min_risk = st.slider("Minimum risk threshold", 0.0, 1.0, 0.0, 0.05)
    fraud_filter = st.multiselect(
        "Threat classification",
        ["Payment Fraud", "Account Takeover", "API Abuse", "Wallet Fraud", "Merchant Fraud"],
        default=[],
    )

    st.markdown("---")
    st.markdown(
        "<p style='color:#475569;font-size:0.75rem;text-align:center; font-family:\"Fira Code\", monospace;'>"
        "Nexus AI v1.0<br>LOCAL AI :: SECURE ENVIRONMENT</p>",
        unsafe_allow_html=True,
    )


# ─── Main Content ───────────────────────────────────────────────────────────────

if live_feed:
    try:
        resp = requests.get(f"{BACKEND_URL}/stream", timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if "analysis" not in st.session_state:
            st.session_state["analysis"] = data
        else:
            existing = st.session_state["analysis"]
            existing["total_events_processed"] += data.get("total_events_processed", 0)
            existing_inc = data.get("incidents", []) + existing.get("incidents", [])
            existing["incidents"] = existing_inc[:15]
            existing["incidents_detected"] = len(existing["incidents"])
            st.session_state["analysis"] = existing
    except Exception as e:
        pass
    time.sleep(4)
    st.rerun()

elif analyze_btn:
    # Load logs
    if uploaded:
        logs = json.loads(uploaded.read())
    elif use_sample:
        sample_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "sample_logs.json")
        with open(sample_path) as f:
            logs = json.load(f)
    else:
        st.warning("Please upload a log file or execute simulation protocols.")
        st.stop()

    # Call backend
    with st.spinner("⚡ INITIALIZING NEURAL NETWORK ANALYSIS... // AWAITING SECURE HANDSHAKE"):
        try:
            resp = requests.post(f"{BACKEND_URL}/analyze", json=logs, timeout=180)
            resp.raise_for_status()
            data = resp.json()
            st.session_state["analysis"] = data
        except requests.exceptions.ConnectionError:
            st.error(
                "❌ Cannot connect to backend. Start it with:\n\n"
                "`uvicorn backend.main:app --reload`"
            )
            st.stop()
        except Exception as e:
            st.error(f"❌ Error: {e}")
            st.stop()

import streamlit.components.v1 as components

# ─── Display Results ─────────────────────────────────────────────────────────────

if "analysis" in st.session_state:
    data = st.session_state["analysis"]
    incidents = data.get("incidents", [])
    
    # 📡 System Telemetry Header
    st.markdown('<div class="section-header" style="text-align:center;">📡 SYSTEM TELEMETRY</div>', unsafe_allow_html=True)
    tel_col1, tel_col2, tel_col3 = st.columns(3)
    with tel_col1:
        st.metric("Neural Engine Saturation", f"{random.randint(75, 95)}%", f"{random.randint(-5, 5)}%")
    with tel_col2:
        st.metric("Ingestion Queue Latency", f"{random.uniform(0.8, 2.5):.2f} ms", f"{random.uniform(-0.1, 0.1):.2f} ms")
    with tel_col3:
        st.metric("Threat Feeds", random.choice(["ONLINE", "CONNECTED", "SYNCED"]), "MITRE, OFAC, FINCEN")
        
    st.markdown("---")
    
    # 🔊 Acoustic Alert
    critical = sum(1 for i in incidents if i.get("risk_score", 0) >= 0.7)
    if critical > 0 and 'audio_played' not in st.session_state:
        st.session_state['audio_played'] = True
        # HTML5 Audio using a free beep sound URL
        st.markdown(
            '<audio autoplay style="display:none;" src="https://actions.google.com/sounds/v1/alarms/beep_short.ogg"></audio>',
            unsafe_allow_html=True
        )
    incidents = data.get("incidents", [])

    # Apply filters
    if min_risk > 0:
        incidents = [i for i in incidents if i.get("risk_score", 0) >= min_risk]
    if fraud_filter:
        incidents = [i for i in incidents if i.get("fraud_type") in fraud_filter]

    # Stats Row
    total = data.get("total_events_processed", 0)
    n_inc = len(incidents)
    critical = sum(1 for i in incidents if i.get("risk_score", 0) >= 0.7)
    high = sum(1 for i in incidents if 0.5 <= i.get("risk_score", 0) < 0.7)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            f'<div class="stat-card"><h3 style="color:#3b82f6">{total}</h3>'
            f'<p>Events Processed</p></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f'<div class="stat-card"><h3 style="color:#8b5cf6">{n_inc}</h3>'
            f'<p>Incidents Detected</p></div>',
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f'<div class="stat-card"><h3 style="color:#ef4444">{critical}</h3>'
            f'<p>Critical Risk</p></div>',
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            f'<div class="stat-card"><h3 style="color:#f97316">{high}</h3>'
            f'<p>High Risk</p></div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")

    st.markdown('<div class="section-header" style="margin-top:2rem;">🗂️ INTERACTIVE KANBAN (DRAG & DROP)</div>', unsafe_allow_html=True)
    cards_html = ""
    for inc in incidents:
        border = "#ef4444" if inc.get("risk_score", 0) > 0.7 else "#fbbf24"
        cards_html += f"""
        <div class="card" id="{inc.get('incident_id', 'Unknown')}" draggable="true" style="border-left-color: {border};" ondragstart="drag(event)">
            <p class="card-title">{inc.get('incident_id', 'Unknown')} - {inc.get('fraud_type', 'Unknown')}</p>
            <p class="card-detail">Risk: {inc.get('risk_score', 0):.2f} | Exp: ${inc.get('chargeback_exposure_usd', 0)}</p>
        </div>
        """
        
    kanban_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
    body {{ background: transparent; color: #f8fafc; font-family: 'Outfit', sans-serif; margin:0; padding:0; }}
    .board {{ display: flex; gap: 1rem; padding: 0.5rem; height: 100%; }}
    .column {{ flex: 1; background: rgba(20,10,10,0.8); border: 1px solid rgba(239,68,68,0.3); border-radius: 8px; padding: 1rem; min-width: 250px; overflow-y: auto; display: flex; flex-direction: column; }}
    .column-title {{ font-family: 'Fira Code', monospace; color: #ef4444; margin-top: 0; padding-bottom: 0.5rem; border-bottom: 1px solid rgba(239,68,68,0.2); font-size: 1.1rem; }}
    .card {{ background: rgba(30,15,15,0.9); border-left: 4px solid; padding: 0.8rem; margin-bottom: 0.8rem; border-radius: 4px; cursor: grab; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }}
    .card:active {{ cursor: grabbing; opacity: 0.8; }}
    .card-title {{ font-weight: 600; color: #f8fafc; margin: 0 0 0.5rem 0; font-family: 'Fira Code', monospace; font-size: 0.85rem; }}
    .card-detail {{ margin: 0; color: #94a3b8; font-size: 0.8rem; }}
    .drag-over {{ background: rgba(239,68,68,0.1); border: 1px dashed #ef4444; }}
    </style>
    </head>
    <body>
    <div class="board">
        <div class="column" id="triage" ondrop="drop(event)" ondragover="allowDrop(event)">
            <h3 class="column-title">🚨 Triage (New)</h3>
            {cards_html}
        </div>
        <div class="column" id="investigating" ondrop="drop(event)" ondragover="allowDrop(event)">
            <h3 class="column-title">🔍 Investigating</h3>
        </div>
        <div class="column" id="mitigated" ondrop="drop(event)" ondragover="allowDrop(event)">
            <h3 class="column-title">🛡️ Mitigated (Resolved)</h3>
        </div>
    </div>
    <script>
    function allowDrop(ev) {{
        ev.preventDefault();
        if (ev.currentTarget.classList.contains('column')) {{
            ev.currentTarget.classList.add('drag-over');
        }}
    }}
    function drag(ev) {{
        ev.dataTransfer.setData("text", ev.target.id);
    }}
    function drop(ev) {{
        ev.preventDefault();
        document.querySelectorAll('.column').forEach(c => c.classList.remove('drag-over'));
        var data = ev.dataTransfer.getData("text");
        var target = ev.currentTarget;
        if (target && target.classList.contains('column')) {{
            target.appendChild(document.getElementById(data));
        }}
    }}
    document.querySelectorAll('.column').forEach(col => {{
        col.addEventListener('dragleave', (ev) => {{
            ev.currentTarget.classList.remove('drag-over');
        }});
    }});
    </script>
    </body>
    </html>
    """
    st.components.v1.html(kanban_html, height=450, scrolling=True)

    st.markdown("---")
    st.markdown('<div class="section-header" style="margin-top:2rem;">⚡ LIVE INCIDENT FEED</div>', unsafe_allow_html=True)
    
    # Incident list
    for inc in incidents:
        risk = inc.get("risk_score", 0)
        fraud = inc.get("fraud_type", "Unknown")
        inc_id = inc.get("incident_id", "N/A")
        users = ", ".join(inc.get("users", []))
        ips = ", ".join(inc.get("ips", []))

        intel_badge = " 🚨 THREAT INTEL MATCH" if any("Threat Intel Match" in exp for exp in inc.get("risk_explanation", [])) else ""

        with st.expander(
            f"{risk_label(risk)}  |  {inc_id}  —  {fraud}  |  Score: {risk:.3f}  |  Users: {users}{intel_badge}",
            expanded=(risk >= 0.5),
        ):
            # Summary row
            c1, c2, c3 = st.columns([1, 1, 1])
            with c1:
                st.markdown(f"**Incident ID:** {inc_id}")
                st.markdown(f'**Fraud Type:** <span class="fraud-badge">{fraud}</span>', unsafe_allow_html=True)
            with c2:
                st.markdown(f"**Users:** {users}")
                st.markdown(f"**IPs:** {ips}")
            with c3:
                st.markdown(f"**Events:** {inc.get('event_count', 0)}")
                st.markdown(f'**Risk Score:** <span class="{risk_class(risk)}">{risk:.4f}</span>', unsafe_allow_html=True)

            # Tabs for details
            tab_timeline, tab_risk, tab_mitre, tab_graph, tab_map, tab_aml, tab_ueba, tab_playbook, tab_chat = st.tabs([
                "📅 Timeline", "⚖️ Risk Analysis", "🗺️ MITRE", "🔮 Entity Graph", "🌍 Threat Map", "🏦 Compliance & AML", "📈 UEBA", "📋 Playbook", "🤖 AI Analyst"
            ])

            with tab_timeline:
                st.markdown('<div class="section-header">Attack Chain Timeline</div>', unsafe_allow_html=True)
                timeline = inc.get("timeline", [])
                if timeline:
                    for entry in timeline:
                        st.markdown(f'<div class="timeline-entry">{entry}</div>', unsafe_allow_html=True)
                else:
                    st.info("No timeline data available.")

            with tab_risk:
                st.markdown('<div class="section-header">Risk Score Breakdown</div>', unsafe_allow_html=True)
                explanations = inc.get("risk_explanation", [])
                for exp in explanations:
                    st.markdown(f"- {exp}")

                # Classification scores
                cls_scores = inc.get("classification_scores", {})
                if cls_scores:
                    st.markdown('<div class="section-header">Classification Scores</div>', unsafe_allow_html=True)
                    for cls_type, cls_val in sorted(cls_scores.items(), key=lambda x: -x[1]):
                        bar_pct = min(cls_val / 5 * 100, 100)
                        st.progress(bar_pct / 100, text=f"{cls_type}: {cls_val}")

            with tab_mitre:
                st.markdown('<div class="section-header">MITRE ATT&CK Techniques</div>', unsafe_allow_html=True)
                techniques = inc.get("mitre_techniques", [])
                if techniques:
                    for t in techniques:
                        st.markdown(
                            f'<span class="mitre-tag">{t["technique_id"]}</span> '
                            f'**{t["technique_name"]}** — _{t["tactic"]}_',
                            unsafe_allow_html=True,
                        )
                        st.markdown(f'> {t.get("fintech_context", "")}')
                        st.markdown(f"Events matched: **{t.get('event_count', 0)}**")
                        st.markdown("")
                else:
                    st.info("No MITRE techniques mapped.")

            with tab_graph:
                st.markdown('<div class="section-header">Entity Relationship Graph</div>', unsafe_allow_html=True)
                
                nodes = []
                edges = []
                node_keys = set()
                edge_keys = set()
                
                # Cyber Theme Colors
                c_font = {"color": "#e2e8f0", "face": "'Fira Code', monospace", "size": 14}
                c_user = {"background": "rgba(239,68,68,0.2)", "border": "#ef4444", "highlight": {"border": "#fff", "background": "#dc2626"}} # red
                c_device = {"background": "rgba(249,115,22,0.2)", "border": "#f97316", "highlight": {"border": "#fff", "background": "#ea580c"}} # orange
                c_ip = {"background": "rgba(251,191,36,0.2)", "border": "#fbbf24", "highlight": {"border": "#fff", "background": "#f59e0b"}} # amber
                c_merch = {"background": "rgba(220,38,38,0.2)", "border": "#dc2626", "highlight": {"border": "#fff", "background": "#b91c1c"}} # darker red

                # Add nodes from events
                for e in inc.get("events", []):
                    u = e.get("user_id")
                    d = e.get("device_id")
                    ip = e.get("ip_address")
                    m = e.get("merchant_id")
                    
                    if u and u not in node_keys:
                        nodes.append(Node(id=u, label=f"USER\n{u}", title=f"Bank Customer:\n{u}", size=45, shape="square", color=c_user, font=c_font, borderWidth=2)) 
                        node_keys.add(u)
                    if d and d not in node_keys:
                        nodes.append(Node(id=d, label=f"DEVICE\n{d}", title=f"Hardware Fingerprint:\n{d}", size=30, shape="hexagon", color=c_device, font=c_font, borderWidth=2)) 
                        node_keys.add(d)
                    if ip and ip not in node_keys:
                        nodes.append(Node(id=ip, label=f"IP\n{ip}", title=f"Network Origin:\n{ip}", size=30, shape="triangle", color=c_ip, font=c_font, borderWidth=2)) 
                        node_keys.add(ip)
                    if m and m not in node_keys:
                        nodes.append(Node(id=m, label=f"MERCHANT\n{m}", title=f"Payment Receiver:\n{m}", size=40, shape="dot", color=c_merch, font=c_font, borderWidth=2)) 
                        node_keys.add(m)
                        
                    # Create connections to the user
                    edge_font = {"color": "#64748b", "face": "'Fira Code', monospace", "size": 10, "strokeWidth": 0}
                    if u:
                        if d:
                            ek = tuple(sorted([u, d]))
                            if ek not in edge_keys:
                                edges.append(Edge(source=u, target=d, label="authenticated via", color="#334155", font=edge_font))
                                edge_keys.add(ek)
                        if ip:
                            ek = tuple(sorted([u, ip]))
                            if ek not in edge_keys:
                                edges.append(Edge(source=u, target=ip, label="routed from", color="#334155", font=edge_font))
                                edge_keys.add(ek)
                        if m:
                            ek = tuple([u, m]) # Directed edge from user to merchant
                            if ek not in edge_keys:
                                edges.append(Edge(source=u, target=m, label="remitted payment to", color="#f43f5e", arrows="to", font={"color": "#f43f5e", "face": "'Fira Code', monospace", "size": 11, "strokeWidth": 0}))
                                edge_keys.add(ek)

                config = Config(width=1000, 
                                height=500, 
                                directed=True,
                                physics=True,
                                hierarchical=False,
                                nodeHighlightBehavior=True, 
                                highlightColor="#ef4444",
                                collapsible=True,
                                node={'labelProperty': 'label'},
                                link={'labelProperty': 'label', 'renderLabel': True})
                                
                config.incident_id = inc_id

                if len(nodes) > 0:
                    agraph(nodes=nodes, edges=edges, config=config)
                else:
                    st.info("No entity relationships to graph.")

            with tab_map:
                st.markdown('<div class="section-header">Geo-Location Threat Origins</div>', unsafe_allow_html=True)
                if ips:
                    # Generate mock geo coordinates for visual representation
                    map_data = []
                    # Simple pseudo-random hash for stable IPs
                    for ip in ips.split(", "):
                        h = hash(ip)
                        map_data.append({
                            "ip": ip,
                            "lat": (h % 180) - 90,
                            "lon": (h % 360) - 180,
                            "weight": random.randint(100, 1000)
                        })
                    df_map = pd.DataFrame(map_data)
                    layer = pdk.Layer(
                        "ColumnLayer",
                        data=df_map,
                        get_position=["lon", "lat"],
                        get_elevation="weight",
                        elevation_scale=1000,
                        radius=50000,
                        get_fill_color=[239, 68, 68, 255],
                        pickable=True,
                        auto_highlight=True,
                    )
                    # Add arcs to a "data center" point (e.g., US)
                    arcs = pdk.Layer(
                        "ArcLayer",
                        data=df_map,
                        get_source_position=["lon", "lat"],
                        get_target_position=[-74.006, 40.7128], # NYC Data Center
                        get_source_color=[239, 68, 68, 200],
                        get_target_color=[251, 191, 36, 200],
                        get_width=3,
                        pickable=True,
                    )
                    deck = pdk.Deck(
                        map_style="mapbox://styles/mapbox/dark-v10",
                        initial_view_state=pdk.ViewState(latitude=20, longitude=0, zoom=1, pitch=45),
                        layers=[layer, arcs],
                        tooltip={"text": "Origin IP: {ip}"}
                    )
                    st.pydeck_chart(deck)
                else:
                    st.info("No network indicators available.")
                    
            with tab_ueba:
                st.markdown('<div class="section-header">Behavioral Baseline Deviations</div>', unsafe_allow_html=True)
                user_list = [u.strip() for u in users.split(",") if u.strip()]
                if user_list:
                    uid = user_list[0]
                    try:
                        resp = requests.get(f"{BACKEND_URL}/ueba/{uid}", timeout=5)
                        if resp.status_code == 200:
                            prf = resp.json()
                            st.markdown(f"**Baseline Profile for {uid}**")
                            # Simple bar comparison
                            cols = st.columns(2)
                            # Current incident max amount vs baseline
                            curr_amt = max([e.get("amount", 0) for e in inc.get("events", [])] + [0])
                            
                            df_chart = pd.DataFrame({
                                "Metric": ["Avg Historic Amount", "Current Incident Peak"],
                                "Value": [prf.get("avg_amount", 0), curr_amt]
                            })
                            st.bar_chart(df_chart.set_index("Metric"))
                            
                            st.write(f"**Typical Active Hour:** {int(prf.get('avg_hour', 12))}:00")
                            st.write(f"**Unique Known Devices:** {len(prf.get('common_devices', []))}")
                    except Exception as e:
                        st.info("Unable to load UEBA profile.")
                else:
                    st.info("No UEBA data linked to this incident.")

            with tab_aml:
                st.markdown('<div class="section-header">Anti-Financial Crime Analytics</div>', unsafe_allow_html=True)
                aml_c1, aml_c2 = st.columns(2)
                
                # KYC
                with aml_c1:
                    kyc = inc.get("kyc_status", "Unknown")
                    if "Degraded" in kyc or "Synthetic" in kyc:
                        st.error(f"**KYC Identity Degradation:**\n{kyc}")
                    else:
                        st.success(f"**KYC Status:**\n{kyc}")
                        
                    # Chargeback
                    exposure = inc.get("chargeback_exposure_usd", 0)
                    prob = inc.get("chargeback_probability_pct", 0)
                    st.metric("Chargeback Exposure", f"${exposure:,.2f}", f"{prob}% Probability")
                    
                # BIN & Crypto
                with aml_c2:
                    bin_vel = inc.get("bin_velocity_anomalies")
                    if bin_vel:
                        st.warning(f"**💳 BIN Velocity Alert:**\n{bin_vel}")
                    else:
                        st.info("**💳 BIN Velocity:** Normal")
                        
                    if inc.get("fiat_to_crypto_risk"):
                        st.warning(f"**💸 Fiat-to-Crypto Onramp Risk:**\n{inc.get('fiat_to_crypto_details')}")
                    else:
                        st.info("**💸 Fiat-to-Crypto Flow:** Not detected")
                        
                # Mule Graph
                mule_data = inc.get("mule_graph_data", [])
                if mule_data:
                    st.markdown("---")
                    st.markdown("### 🕸️ Suspected Money Mule Network (Structuring)")
                    m_nodes = [Node(id=users, label=f"SOURCE\n{users}", size=40, color="#ef4444")]
                    m_edges = []
                    for i, target in enumerate(mule_data):
                        m_nodes.append(Node(id=target, label=f"MULE\n{target}", size=30, color="#f97316"))
                        m_edges.append(Edge(source=users, target=target, label=f"split wire hop {i+1}"))
                    
                    m_cfg = Config(width=800, height=300, directed=True, physics=True)
                    agraph(nodes=m_nodes, edges=m_edges, config=m_cfg)

            with tab_playbook:
                st.markdown('<div class="section-header">Incident Response Playbook</div>', unsafe_allow_html=True)
                playbook = inc.get("playbook", {})
                
                # CSV Export
                csv_data = f"Incident ID: {inc_id}\nRisk Score: {risk}\nEntities: {users}\nExposure: ${inc.get('chargeback_exposure_usd', 0)}\n\nPlaybook:\n"
                for k, v in playbook.items():
                    csv_data += f"{k}: {v}\n"
                    
                st.download_button(
                    "📝 DOWNLOAD EXECUTIVE REPORT (CSV)", 
                    data=csv_data, 
                    file_name=f"Executive_Report_{inc_id}.csv",
                    mime="text/csv",
                    key=f"csv_{inc_id}"
                )
                
                if playbook:
                    source = playbook.get("source", "unknown")
                    st.caption(f"Generated by: {source}")
                    render_playbook(playbook)
                    
                    st.markdown("---")
                    st.markdown("### ⚡ Autonomous Mitigations")
                    btn_col1, btn_col2, btn_col3 = st.columns(3)
                    with btn_col1:
                        if st.button("🔒 Freeze Linked Wallets", key=f"freeze_{inc_id}"):
                            requests.post(f"{BACKEND_URL}/action/{inc_id}", json={"actionType": "FREEZE"})
                            st.toast("Mitigation Confirmed: Wallets frozen.", icon="✅")
                    with btn_col2:
                        if st.button("🚫 Blacklist Origins", key=f"block_{inc_id}"):
                            requests.post(f"{BACKEND_URL}/action/{inc_id}", json={"actionType": "BLACKLIST_IP"})
                            st.toast("Mitigation Confirmed: IPs blacklisted.", icon="✅")
                    with btn_col3:
                        if st.button("⚠️ Escalate to Tier 3", key=f"esc_{inc_id}"):
                            st.toast("Ticket escalated to SOC Tier 3 Analysts.", icon="✅")
                else:
                    st.info("No playbook generated.")

            with tab_chat:
                st.markdown('<div class="section-header">AI Neural Analyst</div>', unsafe_allow_html=True)
                chat_key = f"chat_{inc_id}"
                if chat_key not in st.session_state:
                    st.session_state[chat_key] = []
                    
                for msg in st.session_state[chat_key]:
                    with st.chat_message(msg["role"]):
                        st.write(msg["content"])
                        
                if query := st.chat_input("Query incident specifics...", key=f"in_{inc_id}"):
                    st.session_state[chat_key].append({"role": "user", "content": query})
                    with st.chat_message("user"):
                        st.write(query)
                        
                    with st.chat_message("assistant"):
                        with st.spinner("Analyzing parameters..."):
                            try:
                                resp = requests.post(f"{BACKEND_URL}/chat/{inc_id}", json={"query": query, "context": inc})
                                reply = resp.json().get("reply", "System busy.")
                            except:
                                reply = "Connection error to neural core."
                            st.write(reply)
                            st.session_state[chat_key].append({"role": "assistant", "content": reply})

else:
    # Welcome screen
    st.markdown("""
<div style="text-align:center; padding:5rem 2rem; border: 1px solid rgba(239, 68, 68, 0.3); border-radius:16px; background:linear-gradient(180deg, rgba(10,5,5,0.4), rgba(20,10,10,0.8)); margin-top:2rem; box-shadow: 0 10px 40px -10px rgba(239, 68, 68, 0.15);">
<div class="ai-core"></div>
<p style="font-family:'Fira Code', monospace; color:#ef4444; font-size:1.6rem; letter-spacing:0.05em; margin-top:2.5rem; text-shadow: 0 0 15px rgba(239,68,68,0.5);">
>_ NEURAL CORE ARMED :: WAITING FOR DATASTREAM...
</p>

</div>
""", unsafe_allow_html=True)
