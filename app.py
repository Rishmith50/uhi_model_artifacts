"""
╔══════════════════════════════════════════════════════════════════════════╗
║  🌆 URBAN HEAT ISLAND — NEXUS INTELLIGENCE PLATFORM  v3.0               ║
║  19-Feature Dual-Model ML · NASA GIBS · Real-Time Weather + AQI         ║
║  What-If Simulation · Smart Plantation · City Comparison · PDF Export   ║
╚══════════════════════════════════════════════════════════════════════════╝

REQUIREMENTS:
    pip install streamlit pandas numpy scikit-learn xgboost plotly
               folium streamlit-folium joblib requests
"""

import streamlit as st
import pandas as pd
import numpy as np
import pickle, json, os, warnings, io
import requests
import folium
from streamlit_folium import st_folium
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

# ══════════════════════════════════════════════
#  PAGE CONFIG
# ══════════════════════════════════════════════
st.set_page_config(
    page_title="🌆 UHI Nexus — Urban Heat Intelligence",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════
#  THEME STATE
# ══════════════════════════════════════════════
if "theme" not in st.session_state:
    st.session_state.theme = "dark"

# ══════════════════════════════════════════════
#  GLOBAL CSS  — Cyberpunk Neon-Coral + Deep Navy
# ══════════════════════════════════════════════
DARK_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500;600&display=swap');

*, *::before, *::after { box-sizing: border-box; }

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background: #050B18 !important;
    color: #E2ECF7;
}
.stApp { background: #050B18 !important; }
.main  { background: #050B18 !important; }

/* ── Animated bg mesh ── */
.stApp::before {
    content: '';
    position: fixed; inset: 0; z-index: 0; pointer-events: none;
    background:
        radial-gradient(ellipse 80% 60% at 10% 20%, rgba(255,90,60,0.08) 0%, transparent 60%),
        radial-gradient(ellipse 60% 80% at 90% 80%, rgba(0,200,255,0.07) 0%, transparent 60%),
        radial-gradient(ellipse 40% 40% at 50% 50%, rgba(120,60,255,0.05) 0%, transparent 70%);
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: rgba(8,14,30,0.97) !important;
    border-right: 1px solid rgba(255,100,60,0.2);
    backdrop-filter: blur(20px);
}
section[data-testid="stSidebar"] * { color: #C8D8EC !important; }
section[data-testid="stSidebar"] h3 { color: #FF6A3D !important; font-family:'Syne',sans-serif; font-size:0.85rem; letter-spacing:0.12em; text-transform:uppercase; }

/* ── Hero Banner ── */
.hero-banner {
    background: linear-gradient(135deg, rgba(255,90,45,0.12) 0%, rgba(0,180,255,0.08) 50%, rgba(120,60,255,0.1) 100%);
    border: 1px solid rgba(255,100,60,0.25);
    border-radius: 20px;
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero-banner::before {
    content: '';
    position: absolute; top: -50%; right: -10%;
    width: 600px; height: 600px;
    background: radial-gradient(circle, rgba(255,90,60,0.06) 0%, transparent 70%);
    pointer-events: none;
}
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 2.6rem;
    font-weight: 800;
    background: linear-gradient(90deg, #FF6A3D, #FF9A6C, #00C8FF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.15;
}
.hero-sub {
    font-size: 0.95rem;
    color: #8AA0BC;
    margin-top: 0.6rem;
    letter-spacing: 0.03em;
}
.hero-badges { display:flex; gap:0.6rem; margin-top:1.4rem; flex-wrap:wrap; }
.badge {
    background: rgba(255,106,61,0.12);
    border: 1px solid rgba(255,106,61,0.35);
    border-radius: 50px;
    padding: 0.3rem 0.85rem;
    font-size: 0.72rem;
    color: #FF9A6C;
    font-weight: 600;
    letter-spacing: 0.04em;
}
.badge-blue {
    background: rgba(0,200,255,0.1);
    border-color: rgba(0,200,255,0.3);
    color: #00C8FF;
}
.badge-purple {
    background: rgba(160,100,255,0.1);
    border-color: rgba(160,100,255,0.3);
    color: #C084FC;
}

/* ── Metric Cards ── */
.metric-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.09);
    border-radius: 16px;
    padding: 1.4rem 1.2rem;
    text-align: center;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}
.metric-card::after {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, #FF6A3D, #00C8FF);
    opacity: 0;
    transition: opacity 0.3s;
}
.metric-card:hover { border-color: rgba(255,106,61,0.4); transform: translateY(-3px); box-shadow: 0 8px 24px rgba(0,0,0,0.35); }
.metric-card:hover::after { opacity: 1; }
.metric-value { font-family:'Syne',sans-serif; font-size:2rem; font-weight:700; line-height:1; }
.metric-label { font-size:0.72rem; color:#5E7897; text-transform:uppercase; letter-spacing:0.1em; margin-top:0.5rem; font-weight:600; }
.metric-unit  { font-size:0.82rem; color:#7A90A8; margin-top:0.15rem; }

/* ── Section Titles ── */
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.25rem; font-weight: 700;
    color: #E2ECF7;
    margin: 2rem 0 1rem;
    display: flex; align-items: center; gap: 0.6rem;
}
.section-title::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, rgba(255,106,61,0.4), transparent);
    margin-left: 0.5rem;
}

/* ── Risk Cards ── */
.risk-card-high {
    background: linear-gradient(135deg, rgba(255,60,60,0.12), rgba(255,100,60,0.06));
    border: 1.5px solid rgba(255,60,60,0.45);
    border-radius: 18px; padding: 1.8rem; text-align: center;
    box-shadow: 0 0 40px rgba(255,60,60,0.12);
}
.risk-card-medium {
    background: linear-gradient(135deg, rgba(255,180,0,0.12), rgba(255,130,0,0.06));
    border: 1.5px solid rgba(255,180,0,0.45);
    border-radius: 18px; padding: 1.8rem; text-align: center;
    box-shadow: 0 0 40px rgba(255,180,0,0.12);
}
.risk-card-low {
    background: linear-gradient(135deg, rgba(0,220,120,0.12), rgba(0,180,100,0.06));
    border: 1.5px solid rgba(0,220,120,0.4);
    border-radius: 18px; padding: 1.8rem; text-align: center;
    box-shadow: 0 0 40px rgba(0,220,120,0.1);
}
.risk-prob { font-family:'Syne',sans-serif; font-size:3.2rem; font-weight:800; line-height:1; }
.risk-label-text { font-size:0.82rem; color:#7A90A8; margin-top:0.5rem; }

/* ── Weather Widget ── */
.weather-widget {
    background: linear-gradient(135deg, rgba(0,100,180,0.12), rgba(80,0,180,0.08));
    border: 1px solid rgba(0,180,255,0.2);
    border-radius: 16px; padding: 1.4rem 1.6rem;
}
.weather-temp { font-family:'Syne',sans-serif; font-size:2.8rem; font-weight:700; color:#00C8FF; }
.weather-desc { font-size:0.9rem; color:#8AA0BC; }
.weather-detail { font-size:0.8rem; color:#5E7897; margin-top:0.6rem; line-height:1.8; }

/* ── Plant Cards ── */
.plant-card {
    background: rgba(0,220,120,0.05);
    border: 1px solid rgba(0,220,120,0.18);
    border-radius: 14px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.7rem;
    display: flex; gap: 1rem; align-items: flex-start;
    transition: all 0.25s;
}
.plant-card:hover { border-color: rgba(0,220,120,0.4); transform: translateX(4px); }
.plant-icon { font-size:1.8rem; flex-shrink:0; }
.plant-name  { font-family:'Syne',sans-serif; font-size:0.9rem; font-weight:700; color:#00DC78; }
.plant-desc  { font-size:0.77rem; color:#7A90A8; margin-top:0.2rem; }
.plant-impact{ font-size:0.74rem; color:#5E7897; font-style:italic; margin-top:0.25rem; }

/* ── Impact Box ── */
.impact-box {
    background: rgba(0,220,120,0.06);
    border: 1px solid rgba(0,220,120,0.2);
    border-radius: 14px; padding: 1.2rem;
}
.impact-title { font-family:'Syne',sans-serif; font-size:0.9rem; font-weight:700; color:#00DC78; margin-bottom:0.8rem; }
.impact-item  { font-size:0.8rem; color:#8AA0BC; padding:0.3rem 0; border-bottom:1px solid rgba(255,255,255,0.04); }
.impact-item:last-child { border-bottom:none; }

/* ── Carbon Card ── */
.carbon-card {
    background: rgba(0,200,100,0.06);
    border: 1px solid rgba(0,200,100,0.2);
    border-radius: 14px; padding: 1.3rem;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #FF6A3D, #FF4520) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
    letter-spacing: 0.04em !important;
    transition: all 0.25s !important;
    box-shadow: 0 4px 15px rgba(255,106,61,0.3) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(255,106,61,0.5) !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.03);
    border-radius: 12px; padding: 4px; gap: 4px;
    border: 1px solid rgba(255,255,255,0.07);
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: #5E7897;
    font-family: 'Syne', sans-serif; font-weight:600;
    border-radius: 9px !important; border:none !important;
    transition: all 0.2s;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(255,106,61,0.2), rgba(255,150,100,0.1)) !important;
    color: #FF9A6C !important;
    border: 1px solid rgba(255,106,61,0.35) !important;
}

/* ── Sliders ── */
.stSlider > div > div > div { background: linear-gradient(90deg,#FF6A3D,#FF9A6C) !important; }
.stSlider [role="slider"] { background: #FF6A3D !important; border: 2px solid #FF9A6C !important; }

/* ── Progress bars ── */
.stProgress > div > div { background: linear-gradient(90deg, #FF6A3D, #00C8FF) !important; border-radius:8px !important; }

/* ── Footer ── */
.footer-bar {
    background: rgba(8,14,30,0.9);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px; padding: 1.2rem 2rem;
    margin-top: 3rem; text-align: center;
    color: #3D5166; font-size: 0.78rem;
}

/* ── Selectbox / Inputs ── */
.stSelectbox > div > div {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #E2ECF7 !important;
}
.stTextInput > div > div { background:rgba(255,255,255,0.05)!important; }

/* ── Expander ── */
.streamlit-expanderHeader {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.09) !important;
    border-radius: 10px !important;
    color: #C8D8EC !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
}

/* ── DataFrames ── */
.stDataFrame { border-radius:12px; overflow:hidden; }

/* ── Info/Warning ── */
.stAlert { border-radius: 12px !important; }

/* ── Hide Streamlit chrome ── */
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }
</style>
"""

LIGHT_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500;600&display=swap');
*, *::before, *::after { box-sizing: border-box; }

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background: #F0F4FA !important;
    color: #1A2840;
}
.stApp { background: #F0F4FA !important; }
.main  { background: #F0F4FA !important; }

section[data-testid="stSidebar"] {
    background: #FFFFFF !important;
    border-right: 1px solid #D8E3EF;
}

.hero-banner {
    background: linear-gradient(135deg, #FFF5F0 0%, #F0F8FF 60%, #F5F0FF 100%);
    border: 1px solid #FCDCC8;
    border-radius: 20px; padding: 2.5rem 3rem; margin-bottom: 2rem;
    box-shadow: 0 4px 20px rgba(255,106,61,0.08);
}
.hero-title {
    font-family: 'Syne', sans-serif; font-size: 2.6rem; font-weight:800;
    background: linear-gradient(90deg, #FF5A1F, #E84393, #0099CC);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip:text;
}
.hero-sub { font-size:0.95rem; color:#64748B; margin-top:0.6rem; }
.hero-badges { display:flex; gap:0.6rem; margin-top:1.4rem; flex-wrap:wrap; }
.badge { background:#FFF1EB; border:1px solid #FDBFA0; border-radius:50px; padding:0.3rem 0.85rem; font-size:0.72rem; color:#C94A1A; font-weight:600; }
.badge-blue { background:#EBF6FF; border-color:#A0D4F0; color:#0066AA; }
.badge-purple { background:#F3EBFF; border-color:#C4A0F0; color:#6620AA; }

.metric-card { background:#FFFFFF; border:1px solid #E0EAF5; border-radius:16px; padding:1.4rem 1.2rem; text-align:center; transition:all 0.3s; box-shadow:0 2px 8px rgba(0,0,0,0.05); }
.metric-card:hover { border-color:#FF6A3D; transform:translateY(-3px); box-shadow:0 8px 24px rgba(255,106,61,0.15); }
.metric-value { font-family:'Syne',sans-serif; font-size:2rem; font-weight:700; }
.metric-label { font-size:0.72rem; color:#94A3B8; text-transform:uppercase; letter-spacing:0.1em; margin-top:0.5rem; font-weight:600; }
.metric-unit  { font-size:0.82rem; color:#A0B0C4; }

.section-title { font-family:'Syne',sans-serif; font-size:1.25rem; font-weight:700; color:#1A2840; margin:2rem 0 1rem; display:flex; align-items:center; gap:0.6rem; }
.section-title::after { content:''; flex:1; height:1px; background:linear-gradient(90deg,rgba(255,106,61,0.4),transparent); margin-left:0.5rem; }

.risk-card-high { background:linear-gradient(135deg,#FEE2E2,#FCA5A5); border:1.5px solid #FCA5A5; border-radius:18px; padding:1.8rem; text-align:center; }
.risk-card-medium { background:linear-gradient(135deg,#FEF3C7,#FCD34D); border:1.5px solid #FCD34D; border-radius:18px; padding:1.8rem; text-align:center; }
.risk-card-low { background:linear-gradient(135deg,#DCFCE7,#86EFAC); border:1.5px solid #86EFAC; border-radius:18px; padding:1.8rem; text-align:center; }
.risk-prob { font-family:'Syne',sans-serif; font-size:3.2rem; font-weight:800; }
.risk-label-text { font-size:0.82rem; color:#4B5563; margin-top:0.5rem; }

.weather-widget { background:linear-gradient(135deg,#EBF5FF,#F0EBFF); border:1px solid #C8E0F8; border-radius:16px; padding:1.4rem 1.6rem; }
.weather-temp { font-family:'Syne',sans-serif; font-size:2.8rem; font-weight:700; color:#0077CC; }
.weather-desc { font-size:0.9rem; color:#5A7090; }
.weather-detail { font-size:0.8rem; color:#7A90A8; margin-top:0.6rem; line-height:1.8; }

.plant-card { background:#F0FFF6; border:1px solid #A8E6C0; border-radius:14px; padding:1rem 1.2rem; margin-bottom:0.7rem; display:flex; gap:1rem; align-items:flex-start; transition:all 0.25s; }
.plant-card:hover { border-color:#22C55E; transform:translateX(4px); }
.plant-icon { font-size:1.8rem; flex-shrink:0; }
.plant-name  { font-family:'Syne',sans-serif; font-size:0.9rem; font-weight:700; color:#16803C; }
.plant-desc  { font-size:0.77rem; color:#5A7090; margin-top:0.2rem; }
.plant-impact{ font-size:0.74rem; color:#7A90A8; font-style:italic; margin-top:0.25rem; }

.impact-box { background:#F0FFF6; border:1px solid #A8E6C0; border-radius:14px; padding:1.2rem; }
.impact-title { font-family:'Syne',sans-serif; font-size:0.9rem; font-weight:700; color:#16803C; margin-bottom:0.8rem; }
.impact-item  { font-size:0.8rem; color:#4B5563; padding:0.3rem 0; border-bottom:1px solid rgba(0,0,0,0.06); }
.impact-item:last-child { border-bottom:none; }

.carbon-card { background:#F0FFF6; border:1px solid #A8E6C0; border-radius:14px; padding:1.3rem; }

.stButton > button {
    background: linear-gradient(135deg,#FF6A3D,#FF4520) !important;
    color:white !important; border:none !important; border-radius:10px !important;
    font-family:'Syne',sans-serif !important; font-weight:600 !important;
    box-shadow:0 4px 15px rgba(255,106,61,0.25) !important;
}
.stButton > button:hover { transform:translateY(-2px) !important; box-shadow:0 8px 25px rgba(255,106,61,0.4) !important; }
.stTabs [data-baseweb="tab-list"] { background:#F0F4FA; border-radius:12px; padding:4px; gap:4px; border:1px solid #D8E3EF; }
.stTabs [data-baseweb="tab"] { background:transparent; color:#7A90A8; font-family:'Syne',sans-serif; font-weight:600; border-radius:9px !important; border:none !important; }
.stTabs [aria-selected="true"] { background:linear-gradient(135deg,rgba(255,106,61,0.15),rgba(255,150,100,0.08)) !important; color:#C94A1A !important; border:1px solid rgba(255,106,61,0.3) !important; }
.stSlider > div > div > div { background:linear-gradient(90deg,#FF6A3D,#FF9A6C) !important; }
.stSlider [role="slider"] { background:#FF6A3D !important; }
.stProgress > div > div { background:linear-gradient(90deg,#FF6A3D,#0099CC) !important; border-radius:8px !important; }
.footer-bar { background:#FFFFFF; border:1px solid #D8E3EF; border-radius:14px; padding:1.2rem 2rem; margin-top:3rem; text-align:center; color:#9AAABA; font-size:0.78rem; }
#MainMenu { visibility:hidden; } footer { visibility:hidden; }
</style>
"""

def apply_theme():
    st.markdown(DARK_CSS if st.session_state.theme == "dark" else LIGHT_CSS, unsafe_allow_html=True)

apply_theme()

# Plotly theme helper
def ptheme():
    dark = st.session_state.theme == "dark"
    return {
        "template": "plotly_dark" if dark else "plotly_white",
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor":  "rgba(0,0,0,0)",
        "font_color":    "#C8D8EC" if dark else "#1A2840",
        "grid_color":    "rgba(255,255,255,0.06)" if dark else "rgba(0,0,0,0.07)",
    }

RISK_COLORS  = {"Low": "#00DC78", "Medium": "#FFB400", "High": "#FF4040"}
RISK_EMOJIS  = {"Low": "🟢",    "Medium": "🟡",      "High": "🔴"}
TREE_EMOJIS  = {"Few (0-50/km2)": "🌱", "Moderate (50-150/km2)": "🌿", "Many (150+/km2)": "🌳"}

# ══════════════════════════════════════════════
#  ARTIFACT / DATA LOADING
# ══════════════════════════════════════════════
ARTIFACT_DIR = "uhi_model_artifacts"

FEATURES = [
    "temperature_C","humidity_pct","traffic_density",
    "population_density_per_km2","green_cover_pct",
    "impervious_surface_pct","albedo","ndvi",
    "wind_speed_ms","elevation_m","dist_water_km",
    "building_height_m","road_density","solar_radiation_Wm2",
    "night_light_index","uhi_score","tree_score",
    "zone_type_enc","city_enc",
]

@st.cache_resource
def load_models():
    def _load(fn):
        path = os.path.join(ARTIFACT_DIR, fn)
        with open(path, "rb") as f:
            return pickle.load(f)
    try:
        if not os.path.exists(ARTIFACT_DIR):
            return None
        m = {
            "risk_model":  _load("best_risk_model.pkl"),
            "trees_model": _load("best_trees_model.pkl"),
            "scaler":      _load("scaler.pkl"),
            "le_risk":     _load("le_risk.pkl"),
            "le_trees":    _load("le_trees.pkl"),
            "le_zone":     _load("le_zone.pkl"),
            "le_city":     _load("le_city.pkl"),
        }
        with open(os.path.join(ARTIFACT_DIR,"model_meta.json")) as f:
            m["meta"] = json.load(f)
        return m
    except Exception as e:
        return None

@st.cache_data
def load_dataset():
    for p in ["uhi_dataset.csv","data/uhi_dataset.csv"]:
        if os.path.exists(p):
            return pd.read_csv(p)
    return None

@st.cache_data
def load_tree_data():
    for p in ["tree_data.csv","data/tree_data.csv"]:
        if os.path.exists(p):
            return pd.read_csv(p)
    return None

MODELS = load_models()
DF     = load_dataset()

ZONE_OPTS = ["Residential","Commercial","Industrial","Park","Mixed"]
CITY_OPTS = ["Mumbai","Delhi","Bengaluru","Chennai","Kolkata",
             "Hyderabad","Pune","Jaipur","Ahmedabad","Surat"]

CITY_COORDS = {
    "Mumbai":    (19.0760, 72.8777), "Delhi":     (28.6139, 77.2090),
    "Bengaluru": (12.9716, 77.5946), "Chennai":   (13.0827, 80.2707),
    "Kolkata":   (22.5726, 88.3639), "Hyderabad": (17.3850, 78.4867),
    "Pune":      (18.5204, 73.8567), "Jaipur":    (26.9124, 75.7873),
    "Ahmedabad": (23.0225, 72.5714), "Surat":     (21.1702, 72.8311),
}

# ══════════════════════════════════════════════
#  PREDICTION ENGINE  (19 features + fallback)
# ══════════════════════════════════════════════
def predict_risk(inp: dict, zone_str: str, city_str: str):
    """Returns (heat_risk_label, trees_label, risk_proba, trees_proba)"""
    if MODELS:
        le_zone  = MODELS["le_zone"]
        le_city  = MODELS["le_city"]
        le_risk  = MODELS["le_risk"]
        le_trees = MODELS["le_trees"]
        zone_enc = le_zone.transform([zone_str])[0] if zone_str in le_zone.classes_ else 0
        city_enc = le_city.transform([city_str])[0] if city_str in le_city.classes_ else 0
        row = [inp.get(f, 0) for f in FEATURES[:-2]] + [zone_enc, city_enc]
        X = np.array(row).reshape(1, -1)
        rp  = MODELS["risk_model"].predict(X)[0]
        tp  = MODELS["trees_model"].predict(X)[0]
        rpr = MODELS["risk_model"].predict_proba(X)[0]
        tpr = MODELS["trees_model"].predict_proba(X)[0]
        return le_risk.inverse_transform([rp])[0], le_trees.inverse_transform([tp])[0], rpr, tpr

    # Rule-based fallback
    temp  = inp.get("temperature_C", 30)
    green = inp.get("green_cover_pct", 25)
    imp   = inp.get("impervious_surface_pct", 55)
    ndvi  = inp.get("ndvi", 0.35)
    uhi   = inp.get("uhi_score", 0.45)
    score = (temp/50)*0.30 + (imp/100)*0.25 + (1-ndvi)*0.20 + uhi*0.25

    if score < 0.35:   risk_l, rpr = "Low",    np.array([0.75, 0.20, 0.05])
    elif score < 0.60: risk_l, rpr = "Medium", np.array([0.15, 0.70, 0.15])
    else:              risk_l, rpr = "High",   np.array([0.05, 0.20, 0.75])

    if green > 40 and ndvi > 0.5:   tree_l, tpr = "Few (0-50/km2)",       np.array([0.75, 0.15, 0.10])
    elif green > 20:                 tree_l, tpr = "Moderate (50-150/km2)",np.array([0.15, 0.70, 0.15])
    else:                            tree_l, tpr = "Many (150+/km2)",      np.array([0.05, 0.15, 0.80])
    return risk_l, tree_l, rpr, tpr

def heat_index_calc(temp, hum):
    return round(temp * hum / 100, 2)

# ══════════════════════════════════════════════
#  LIVE APIs
# ══════════════════════════════════════════════
@st.cache_data(ttl=300)
def get_weather(lat, lon, city):
    try:
        url = (f"https://api.open-meteo.com/v1/forecast"
               f"?latitude={lat}&longitude={lon}"
               f"&current=temperature_2m,relative_humidity_2m,wind_speed_10m,"
               f"apparent_temperature,precipitation,weather_code&timezone=auto")
        d = requests.get(url, timeout=6).json()["current"]
        wmo = {0:"Clear Sky ☀️",1:"Mainly Clear 🌤️",2:"Partly Cloudy ⛅",3:"Overcast ☁️",
               45:"Foggy 🌫️",51:"Light Drizzle 🌦️",61:"Light Rain 🌧️",80:"Showers 🌦️",95:"Thunderstorm ⛈️"}
        return {"city":city,"temp":round(d["temperature_2m"],1),
                "humidity":round(d["relative_humidity_2m"],1),
                "feels":round(d.get("apparent_temperature",d["temperature_2m"]),1),
                "wind":round(d.get("wind_speed_10m",0),1),
                "rain":round(d.get("precipitation",0),2),
                "desc":wmo.get(d.get("weather_code",0),"Clear ☀️"),
                "time":datetime.now().strftime("%H:%M")}
    except:
        return {"city":city,"temp":33.5,"humidity":68.0,"feels":37.2,
                "wind":12.0,"rain":0.0,"desc":"Partly Cloudy ⛅","time":"Live"}

@st.cache_data(ttl=600)
def get_aqi(lat, lon):
    try:
        url = (f"https://air-quality-api.open-meteo.com/v1/air-quality"
               f"?latitude={lat}&longitude={lon}"
               f"&current=pm2_5,pm10,carbon_monoxide,nitrogen_dioxide,ozone,european_aqi")
        d = requests.get(url, timeout=6).json().get("current", {})
        aqi = int(d.get("european_aqi", 48))
        pm25, pm10 = round(d.get("pm2_5",15.0),1), round(d.get("pm10",25.0),1)
        no2,  o3   = round(d.get("nitrogen_dioxide",20.0),1), round(d.get("ozone",60.0),1)
        if   aqi <= 20: cat, clr = "Good 🟢",      "#00DC78"
        elif aqi <= 40: cat, clr = "Fair 🟡",      "#FFB400"
        elif aqi <= 60: cat, clr = "Moderate 🟠",  "#FF7A00"
        elif aqi <= 80: cat, clr = "Poor 🔴",       "#FF3333"
        else:           cat, clr = "Very Poor 🟣",  "#C040FF"
        return {"aqi":aqi,"category":cat,"color":clr,"pm25":pm25,"pm10":pm10,"no2":no2,"o3":o3}
    except:
        return {"aqi":48,"category":"Fair 🟡","color":"#FFB400","pm25":15.0,"pm10":25.0,"no2":20.0,"o3":60.0}

def carbon_offset_calc(green_cover, area_km2=500, trees_per_ha=400):
    green_ha   = (green_cover/100) * area_km2 * 100
    total_trees = int(green_ha * trees_per_ha)
    co2_tonnes  = round(total_trees * 21.77 / 1000, 1)
    return {"trees":total_trees,"co2_tonnes":co2_tonnes,
            "cars_offset":int(co2_tonnes/4.6),"flights_offset":int(co2_tonnes/0.9),
            "energy_mwh":round(co2_tonnes*0.43,0),"money_usd":int(co2_tonnes*50)}

def recommend_trees_csv(temp, hum, green_cover, aqi_val, space=15):
    df = load_tree_data()
    if df is None: return None
    df = df.copy()
    df["score"] = 0
    if temp > 35:   df["score"] += df["cooling_score"] * 3
    elif temp > 30: df["score"] += df["cooling_score"] * 2
    if aqi_val > 50:   df["score"] += df["pollution_control_score"] * 2.5
    elif aqi_val > 35: df["score"] += df["pollution_control_score"] * 1.5
    if green_cover < 10:  df["score"] += df["growth_rate"]*2 + df["oxygen_kg_per_year"]/50
    elif green_cover < 20: df["score"] += df["growth_rate"] + df["oxygen_kg_per_year"]/100
    df = df[df["space_m"] <= space]
    df["score"] -= df["maintenance_level"] * 0.5
    top = df.nlargest(3, "score")
    return top if len(top) > 0 else None

# ══════════════════════════════════════════════
#  NASA + FOLIUM MAP
# ══════════════════════════════════════════════
def build_nasa_map(lat, lon, risk_label, risk_proba, params: dict, city_name):
    dark = st.session_state.theme == "dark"
    tiles = ("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
             if dark else
             "https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png")

    m = folium.Map(location=[lat, lon], zoom_start=5, tiles=None, prefer_canvas=True)
    folium.TileLayer(tiles=tiles, attr="CartoDB", name="Base Map", max_zoom=19).add_to(m)
    folium.TileLayer(
        tiles="https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/MODIS_Terra_Land_Surface_Temp_Day/default/2024-06-01/GoogleMapsCompatible_Level7/{z}/{y}/{x}.jpg",
        attr="NASA GIBS MODIS LST", name="🛰️ NASA Land Surface Temp",
        opacity=0.42, max_zoom=7
    ).add_to(m)

    # Scatter risk zone points around India
    np.random.seed(42)
    n = 50
    z_lats = lat + np.random.uniform(-7, 7, n)
    z_lons = lon + np.random.uniform(-9, 9, n)
    z_temps = np.random.uniform(22, 44, n)
    z_green = np.random.uniform(5, 50, n)
    z_imp   = np.random.uniform(30, 90, n)
    z_ndvi  = np.random.uniform(0.1, 0.7, n)
    z_uhi   = np.random.uniform(0.2, 0.8, n)

    dummy_inp = lambda t, g, imp, nd, u: {
        "temperature_C":t,"green_cover_pct":g,"impervious_surface_pct":imp,
        "ndvi":nd,"uhi_score":u,"humidity_pct":65,"traffic_density":0.5,
        "population_density_per_km2":8000,"albedo":0.25,"wind_speed_ms":3,
        "elevation_m":50,"dist_water_km":5,"building_height_m":15,
        "road_density":0.5,"solar_radiation_Wm2":600,"night_light_index":0.4,
        "tree_score":50,
    }
    for i in range(n):
        rl, tl, rpr, _ = predict_risk(dummy_inp(z_temps[i], z_green[i], z_imp[i], z_ndvi[i], z_uhi[i]),
                                      "Residential","Mumbai")
        rp = rpr[2] if len(rpr)==3 else rpr[1] if len(rpr)==2 else 0.5
        color = "#FF3333" if rl=="High" else "#FFB400" if rl=="Medium" else "#00DC78"
        radius = 6 + rp*18
        folium.CircleMarker(
            location=[z_lats[i], z_lons[i]], radius=radius,
            color=color, fill=True, fill_color=color, fill_opacity=0.5, weight=1.5,
            popup=folium.Popup(
                f"<div style='font-family:sans-serif;width:190px;background:#0F172A;color:#E2E8F0;padding:8px;border-radius:8px;'>"
                f"<b style='color:{color};'>{'🔴 HIGH' if rl=='High' else '🟡 MEDIUM' if rl=='Medium' else '🟢 LOW'} RISK</b><br>"
                f"🌡️ {z_temps[i]:.1f}°C &nbsp;|&nbsp; 🌿 {z_green[i]:.0f}%<br>"
                f"📊 Risk Score: {rp*100:.0f}%</div>", max_width=210)
        ).add_to(m)

    # Selected city marker
    rl = risk_label
    color_main = "#FF3333" if rl=="High" else "#FFB400" if rl=="Medium" else "#00DC78"
    folium.Marker(
        location=[lat, lon],
        popup=folium.Popup(
            f"<div style='font-family:sans-serif;background:#0F172A;color:#E2E8F0;padding:10px;border-radius:8px;'>"
            f"<b>📍 {city_name}</b><br>"
            f"🌡️ {params.get('temperature_C',32)}°C | 💧{params.get('humidity_pct',65)}%<br>"
            f"🌿 Green: {params.get('green_cover_pct',25)}% | 🏗️ Imp: {params.get('impervious_surface_pct',55)}%<br>"
            f"<b style='color:{color_main};'>{'🔴 HIGH' if rl=='High' else '🟡 MEDIUM' if rl=='Medium' else '🟢 LOW'} RISK</b></div>",
            max_width=230),
        icon=folium.Icon(color="red" if rl=="High" else "orange" if rl=="Medium" else "green",
                         icon="star", prefix="fa"),
        tooltip=f"📍 {city_name} — {rl} Risk"
    ).add_to(m)

    # All 10 city markers
    for c, (clat, clon) in CITY_COORDS.items():
        if c != city_name:
            folium.CircleMarker(location=[clat, clon], radius=4,
                color="#60A5FA", fill=True, fill_color="#60A5FA", fill_opacity=0.7,
                tooltip=c
            ).add_to(m)

    # Legend
    m.get_root().html.add_child(folium.Element("""
    <div style="position:fixed;bottom:28px;left:28px;z-index:1000;
                background:rgba(5,11,24,0.95);border:1px solid rgba(255,255,255,0.15);
                border-radius:12px;padding:12px 16px;font-family:sans-serif;font-size:12px;color:#E2E8F0;min-width:170px;">
        <b style="color:#FF9A6C;">🗺️ Heat Zone Legend</b><br><br>
        <span style="color:#FF3333;">●</span> High Heat Risk<br>
        <span style="color:#FFB400;">●</span> Medium Heat Risk<br>
        <span style="color:#00DC78;">●</span> Low Heat Risk<br>
        <span style="color:#60A5FA;">●</span> Other Cities<br>
        <span style="color:#60A5FA;">■</span> NASA LST Overlay<br>
        ⭐ Selected City<br><br>
        <small style="color:#5E7897;">Click markers for details</small>
    </div>"""))
    folium.LayerControl().add_to(m)
    return m

# ══════════════════════════════════════════════
#  HTML REPORT GENERATOR
# ══════════════════════════════════════════════
def generate_report(city, params, risk_label, risk_proba, tree_label, tree_proba,
                    weather, aqi_data, carbon, area_km2):
    color = "#FF3333" if risk_label=="High" else "#FFB400" if risk_label=="Medium" else "#00DC78"
    hi = heat_index_calc(params.get("temperature_C",32), params.get("humidity_pct",65))
    now = datetime.now().strftime("%d %B %Y, %H:%M")
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<title>UHI Nexus Report — {city}</title>
<style>
body{{font-family:Arial,sans-serif;background:#050B18;color:#E2ECF7;margin:0;padding:2rem;}}
h1{{color:#FF9A6C;border-bottom:2px solid #FF6A3D;padding-bottom:0.6rem;font-size:1.8rem;}}
h2{{color:#00C8FF;margin-top:2rem;font-size:1.2rem;}}
.badge{{display:inline-block;background:{color}22;border:2px solid {color};
        color:{color};font-size:1.4rem;font-weight:700;padding:0.8rem 1.8rem;
        border-radius:10px;margin:0.8rem 0;}}
table{{width:100%;border-collapse:collapse;margin:0.8rem 0;}}
td,th{{border:1px solid #1E3050;padding:0.6rem 0.9rem;text-align:left;font-size:0.85rem;}}
th{{background:#0A1828;color:#7A90A8;}}
tr:nth-child(even){{background:#080E1C;}}
.hl{{color:#FF9A6C;font-weight:600;}}
.footer{{margin-top:2.5rem;color:#3D5166;font-size:0.76rem;border-top:1px solid #0A1828;padding-top:0.8rem;}}
</style></head><body>
<h1>🌆 UHI Nexus Intelligence Report</h1>
<p style="color:#5E7897;">Generated: {now} | City: <span class="hl">{city}</span></p>

<h2>📊 Heat Risk Assessment</h2>
<div class="badge">{'🔴 HIGH' if risk_label=='High' else '🟡 MEDIUM' if risk_label=='Medium' else '🟢 LOW'} HEAT RISK</div>
<p>Heat Index: <span class="hl">{hi:.2f}</span> | Tree Need: <span class="hl">{tree_label}</span></p>

<h2>🌍 Environmental Parameters (19-Feature ML)</h2>
<table>
<tr><th>Parameter</th><th>Value</th><th>Indicator</th></tr>
<tr><td>Temperature</td><td>{params.get('temperature_C',32):.1f} °C</td><td>{'🔴' if params.get('temperature_C',32)>35 else '🟡' if params.get('temperature_C',32)>28 else '🟢'}</td></tr>
<tr><td>Humidity</td><td>{params.get('humidity_pct',65):.0f} %</td><td>{'🔴' if params.get('humidity_pct',65)>80 else '🟡' if params.get('humidity_pct',65)>60 else '🟢'}</td></tr>
<tr><td>Green Cover</td><td>{params.get('green_cover_pct',25):.1f} %</td><td>{'🟢' if params.get('green_cover_pct',25)>30 else '🟡' if params.get('green_cover_pct',25)>15 else '🔴'}</td></tr>
<tr><td>Impervious Surface</td><td>{params.get('impervious_surface_pct',55):.0f} %</td><td>{'🔴' if params.get('impervious_surface_pct',55)>70 else '🟡' if params.get('impervious_surface_pct',55)>50 else '🟢'}</td></tr>
<tr><td>NDVI</td><td>{params.get('ndvi',0.35):.3f}</td><td>{'🟢' if params.get('ndvi',0.35)>0.5 else '🟡' if params.get('ndvi',0.35)>0.3 else '🔴'}</td></tr>
<tr><td>Traffic Density</td><td>{params.get('traffic_density',0.5):.2f}</td><td>{'🔴' if params.get('traffic_density',0.5)>0.7 else '🟡' if params.get('traffic_density',0.5)>0.4 else '🟢'}</td></tr>
<tr><td>UHI Score</td><td>{params.get('uhi_score',0.45):.3f}</td><td>{'🔴' if params.get('uhi_score',0.45)>0.6 else '🟡' if params.get('uhi_score',0.45)>0.4 else '🟢'}</td></tr>
<tr><td>Solar Radiation</td><td>{params.get('solar_radiation_Wm2',600):.0f} W/m²</td><td>—</td></tr>
<tr><td>Wind Speed</td><td>{params.get('wind_speed_ms',3.5):.1f} m/s</td><td>—</td></tr>
<tr><td>Building Height</td><td>{params.get('building_height_m',15):.0f} m</td><td>—</td></tr>
<tr><td>Population Density</td><td>{params.get('population_density_per_km2',8000):,.0f}/km²</td><td>—</td></tr>
</table>

<h2>🌦️ Live Weather Data</h2>
<table><tr><th>Metric</th><th>Value</th></tr>
<tr><td>Temperature</td><td>{weather['temp']}°C (Feels {weather['feels']}°C)</td></tr>
<tr><td>Humidity</td><td>{weather['humidity']}%</td></tr>
<tr><td>Wind Speed</td><td>{weather['wind']} km/h</td></tr>
<tr><td>Precipitation</td><td>{weather['rain']} mm</td></tr>
<tr><td>Conditions</td><td>{weather['desc']}</td></tr>
</table>

<h2>💨 Air Quality Index</h2>
<table><tr><th>Metric</th><th>Value</th></tr>
<tr><td>European AQI</td><td>{aqi_data['aqi']} — {aqi_data['category']}</td></tr>
<tr><td>PM2.5</td><td>{aqi_data['pm25']} µg/m³</td></tr>
<tr><td>PM10</td><td>{aqi_data['pm10']} µg/m³</td></tr>
<tr><td>NO₂</td><td>{aqi_data['no2']} µg/m³</td></tr>
<tr><td>Ozone</td><td>{aqi_data['o3']} µg/m³</td></tr>
</table>

<h2>🌱 Carbon Offset ({area_km2} km² city area)</h2>
<table><tr><th>Metric</th><th>Value</th></tr>
<tr><td>Estimated Urban Trees</td><td>{carbon['trees']:,}</td></tr>
<tr><td>CO₂ Absorbed/yr</td><td>{carbon['co2_tonnes']:,} tonnes</td></tr>
<tr><td>Equivalent Cars Removed</td><td>{carbon['cars_offset']:,} vehicles</td></tr>
<tr><td>Equivalent Flights Offset</td><td>{carbon['flights_offset']:,} flights</td></tr>
<tr><td>Energy Savings</td><td>{carbon['energy_mwh']:,} MWh/yr</td></tr>
<tr><td>Economic Value</td><td>USD {carbon['money_usd']:,}/yr</td></tr>
</table>

<h2>💡 Key Sustainability Insights</h2>
<ul>
<li>Increasing green cover by 20% could lower local temperature by <b>2.4–4.8°C</b></li>
<li>Each 1% green cover increase reduces AQI by approximately <b>1.8 units</b></li>
<li>Urban forests retain <b>40% more rainwater</b>, reducing flood risk significantly</li>
<li>Green infrastructure saves <b>USD 2.7M/year</b> per 1,000 trees in public health costs</li>
<li>Reducing traffic density by 0.3 units cuts anthropogenic heat by <b>18–24%</b></li>
</ul>

<div class="footer">🌆 UHI Nexus Intelligence Platform v3.0 · 19-Feature Dual-Model ML ·
NASA GIBS · Open-Meteo API · Built for Urban Planning & Sustainability · {now}</div>
</body></html>"""
    return html.encode("utf-8")

# ══════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════
with st.sidebar:
    dark = st.session_state.theme == "dark"
    st.markdown(f"""
    <div style='text-align:center; padding:1.2rem 0 1rem;'>
        <div style='font-size:2.8rem; filter:drop-shadow(0 0 10px rgba(255,106,61,0.6));'>🌆</div>
        <div style='font-family:"Syne",sans-serif; font-size:1.1rem; font-weight:800; margin-top:0.5rem;
                    background:linear-gradient(90deg,#FF6A3D,#00C8FF);
                    -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;'>
            UHI Nexus
        </div>
        <div style='font-size:0.72rem; opacity:0.6; letter-spacing:0.08em;'>Urban Heat Intelligence v3.0</div>
    </div>""", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        if st.button("🌙 Dark", use_container_width=True):
            st.session_state.theme = "dark"; st.rerun()
    with c2:
        if st.button("☀️ Light", use_container_width=True):
            st.session_state.theme = "light"; st.rerun()

    st.markdown("---")
    st.markdown("### 🏙️ Location")
    city_sel = st.selectbox("Select City", CITY_OPTS, index=0, label_visibility="collapsed")
    zone_sel = st.selectbox("Zone Type", ZONE_OPTS, index=0)
    lat, lon = CITY_COORDS.get(city_sel, (19.076, 72.877))

    st.markdown("---")
    st.markdown("### 🌡️ Thermal Parameters")
    temperature  = st.slider("🌡️ Temperature (°C)", 20.0, 48.0, 34.0, 0.5)
    humidity     = st.slider("💧 Humidity (%)", 20.0, 95.0, 65.0, 1.0)
    uhi_score_v  = st.slider("🏙️ UHI Score", 0.0, 1.0, 0.45, 0.01)
    solar_rad    = st.slider("☀️ Solar Radiation (W/m²)", 100, 1000, 600, 10)
    night_light  = st.slider("💡 Night Light Index", 0.0, 1.0, 0.4, 0.01)

    st.markdown("### 🌿 Environmental")
    green_cover  = st.slider("🌳 Green Cover (%)", 0.0, 80.0, 22.0, 0.5)
    ndvi_val     = st.slider("🍃 NDVI", 0.0, 1.0, 0.35, 0.01)
    impervious   = st.slider("🏗️ Impervious Surface (%)", 0.0, 100.0, 60.0, 1.0)
    albedo_val   = st.slider("🔆 Albedo", 0.05, 0.90, 0.25, 0.01)
    tree_score_v = st.slider("🌲 Tree Score", 0, 100, 40, 1)

    st.markdown("### 🚗 Urban Fabric")
    traffic_dens  = st.slider("🚗 Traffic Density", 0.0, 1.0, 0.55, 0.01)
    pop_density   = st.slider("👥 Population (/km²)", 100, 50000, 10000, 100)
    build_height  = st.slider("🏢 Building Height (m)", 3, 80, 18, 1)
    road_dens     = st.slider("🛣️ Road Density", 0.0, 1.0, 0.5, 0.01)
    elevation_v   = st.slider("⛰️ Elevation (m)", 0.0, 1000.0, 50.0, 5.0)
    dist_water_v  = st.slider("💦 Dist. to Water (km)", 0.0, 50.0, 8.0, 0.5)

    st.markdown("---")
    st.markdown("### ⚙️ Features")
    show_aqi      = st.toggle("💨 Live AQI", value=True)
    show_carbon   = st.toggle("🌱 Carbon Offset", value=True)
    show_compare  = st.toggle("🏙️ City Comparison", value=True)
    show_whatif   = st.toggle("🔬 What-If Simulator", value=True)

    if MODELS:
        meta = MODELS.get("meta", {})
        st.markdown("---")
        st.markdown(f"""
        <div style='font-size:0.74rem; line-height:2; background:rgba(255,106,61,0.08);
                    border:1px solid rgba(255,106,61,0.2); border-radius:10px; padding:0.8rem;'>
            🏆 <b>Risk Model:</b> {meta.get('best_risk_model','Decision Tree')}<br>
            🌳 <b>Tree Model:</b> {meta.get('best_trees_model','Gradient Boosting')}<br>
            🎯 <b>Accuracy:</b> {meta.get('test_accuracy_risk',0):.2%}<br>
            📐 <b>F1 Score:</b> {meta.get('test_f1_risk',0):.2%}<br>
            📦 <b>Dataset:</b> 5,000 samples
        </div>""", unsafe_allow_html=True)
    else:
        st.info("⚙️ Demo mode — place model artifacts in `uhi_model_artifacts/`")


# Build input dict
inp_params = {
    "temperature_C":               temperature,
    "humidity_pct":                humidity,
    "traffic_density":             traffic_dens,
    "population_density_per_km2":  pop_density,
    "green_cover_pct":             green_cover,
    "impervious_surface_pct":      impervious,
    "albedo":                      albedo_val,
    "ndvi":                        ndvi_val,
    "wind_speed_ms":               3.5,
    "elevation_m":                 elevation_v,
    "dist_water_km":               dist_water_v,
    "building_height_m":           build_height,
    "road_density":                road_dens,
    "solar_radiation_Wm2":         solar_rad,
    "night_light_index":           night_light,
    "uhi_score":                   uhi_score_v,
    "tree_score":                  tree_score_v,
}

# ══════════════════════════════════════════════
#  MAIN — FETCH DATA
# ══════════════════════════════════════════════
weather  = get_weather(lat, lon, city_sel)
aqi_data = get_aqi(lat, lon) if show_aqi else {"aqi":48,"category":"Fair 🟡","color":"#FFB400","pm25":15.0,"pm10":25.0,"no2":20.0,"o3":60.0}
risk_label, tree_label, risk_proba, tree_proba = predict_risk(inp_params, zone_sel, city_sel)
heat_idx = heat_index_calc(temperature, humidity)
carbon   = carbon_offset_calc(green_cover)

# Risk probability display
if MODELS and len(risk_proba) == 3:
    risk_pct_high = risk_proba[2] * 100  # assumes order Low/Medium/High from meta
    # Get index from meta
    meta = MODELS.get("meta", {})
    classes = meta.get("risk_classes", ["High","Low","Medium"])
    high_idx = classes.index("High") if "High" in classes else 2
    med_idx  = classes.index("Medium") if "Medium" in classes else 1
    low_idx  = classes.index("Low") if "Low" in classes else 0
    risk_pct_high   = risk_proba[high_idx]*100
    risk_pct_medium = risk_proba[med_idx]*100
    risk_pct_low    = risk_proba[low_idx]*100
elif len(risk_proba) == 3:
    risk_pct_high, risk_pct_medium, risk_pct_low = risk_proba[2]*100, risk_proba[1]*100, risk_proba[0]*100
else:
    risk_pct_high, risk_pct_medium, risk_pct_low = risk_proba[1]*100, 0, risk_proba[0]*100

main_risk_pct = risk_pct_high if risk_label=="High" else risk_pct_medium if risk_label=="Medium" else risk_pct_low

# ══════════════════════════════════════════════
#  HERO BANNER
# ══════════════════════════════════════════════
st.markdown("""
<div class="hero-banner">
    <div class="hero-title">🌆 Urban Heat Island Nexus</div>
    <div class="hero-title" style="font-size:1.6rem;">Intelligence & Decision Support Platform</div>
    <div class="hero-sub">19-Feature Dual-Model ML · NASA GIBS Satellite Maps · Real-Time Weather & AQI · Carbon Offset · Smart Plantation</div>
    <div class="hero-badges">
        <span class="badge">🤖 Dual ML Models</span>
        <span class="badge">🛰️ NASA GIBS</span>
        <span class="badge badge-blue">⚡ Live Weather</span>
        <span class="badge badge-blue">💨 Real-Time AQI</span>
        <span class="badge badge-purple">🔬 What-If Engine</span>
        <span class="badge badge-purple">🌱 Carbon Offset</span>
        <span class="badge">🏙️ City Comparison</span>
        <span class="badge badge-blue">📄 HTML Export</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════
#  NAVIGATION TABS
# ══════════════════════════════════════════════
tab_main, tab_map, tab_dataset, tab_model, tab_compare = st.tabs([
    "🔮 Predictor & Analysis",
    "🗺️ NASA Heat Map",
    "📊 Dataset Explorer",
    "📈 Model Performance",
    "🏙️ City Comparison",
])

# ═══════════════════════════════════════════════════════════
#  TAB 1 — PREDICTOR & ANALYSIS
# ═══════════════════════════════════════════════════════════
with tab_main:
    # ── Weather Strip ──
    st.markdown('<div class="section-title">🌦️ Live Weather & Air Quality</div>', unsafe_allow_html=True)
    pt = ptheme()
    w_cols = st.columns([1.8, 1, 1, 1, 1])
    with w_cols[0]:
        st.markdown(f"""
        <div class="weather-widget">
            <div style="font-size:0.78rem;color:#5E7897;margin-bottom:0.4rem;">
                📍 {weather['city']} · Live · {weather['time']}
            </div>
            <div style="display:flex;align-items:baseline;gap:0.5rem;">
                <div class="weather-temp">{weather['temp']}°C</div>
                <div class="weather-desc">{weather['desc']}</div>
            </div>
            <div class="weather-detail">
                💧 {weather['humidity']}% &nbsp;|&nbsp;
                🌬️ {weather['wind']} km/h &nbsp;|&nbsp;
                🌡️ Feels {weather['feels']}°C &nbsp;|&nbsp;
                🌧️ {weather['rain']} mm
                {' &nbsp;|&nbsp; 💨 AQI <b style="color:' + aqi_data["color"] + ';">' + str(aqi_data["aqi"]) + ' ' + aqi_data["category"] + '</b>' if show_aqi else ''}
            </div>
        </div>""", unsafe_allow_html=True)
    for col, (lbl, val, unit, clr) in zip(w_cols[1:], [
        ("🌡️ Air Temp",  weather["temp"],     "°C",    "#FF9A6C"),
        ("💧 Humidity",  weather["humidity"], "%",     "#00C8FF"),
        ("🌬️ Wind",      weather["wind"],     "km/h",  "#C084FC"),
        ("💨 AQI" if show_aqi else "🌡️ Feels",
         aqi_data["aqi"] if show_aqi else weather["feels"],
         aqi_data["category"].split()[0] if show_aqi else "°C",
         aqi_data["color"] if show_aqi else "#F472B6"),
    ]):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value" style="color:{clr};">{val}</div>
                <div class="metric-unit">{unit}</div>
                <div class="metric-label">{lbl}</div>
            </div>""", unsafe_allow_html=True)

    # ── AQI Detail ──
    if show_aqi:
        st.markdown('<div class="section-title">💨 Air Quality Breakdown</div>', unsafe_allow_html=True)
        aq_cols = st.columns(5)
        for col, (lbl, val, unit, clr) in zip(aq_cols, [
            ("AQI Score",  aqi_data["aqi"],      aqi_data["category"], aqi_data["color"]),
            ("PM2.5",      aqi_data["pm25"],      "µg/m³",              "#00C8FF"),
            ("PM10",       aqi_data["pm10"],      "µg/m³",              "#C084FC"),
            ("NO₂",        aqi_data["no2"],       "µg/m³",              "#FFB400"),
            ("Ozone",      aqi_data["o3"],        "µg/m³",              "#00DC78"),
        ]):
            with col:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value" style="color:{clr};font-size:1.6rem;">{val}</div>
                    <div class="metric-unit" style="font-size:0.76rem;">{unit}</div>
                    <div class="metric-label">{lbl}</div>
                </div>""", unsafe_allow_html=True)

    # ── Prediction Row ──
    st.markdown('<div class="section-title">🔮 Heat Risk Prediction & Dual-Model Analysis</div>', unsafe_allow_html=True)
    pred_col, score_col, gauge_col, tree_col = st.columns([1.2, 0.9, 1.2, 1])

    with pred_col:
        risk_card_cls = f"risk-card-{'high' if risk_label=='High' else 'medium' if risk_label=='Medium' else 'low'}"
        rc = "#FF4040" if risk_label=="High" else "#FFB400" if risk_label=="Medium" else "#00DC78"
        st.markdown(f"""
        <div class="{risk_card_cls}">
            <div style="font-size:1.6rem;">{RISK_EMOJIS[risk_label]}</div>
            <div style="font-family:'Syne',sans-serif;font-size:1.4rem;font-weight:800;color:{rc};margin:0.4rem 0;">
                {risk_label.upper()} RISK
            </div>
            <div class="risk-prob" style="color:{rc};">{main_risk_pct:.1f}%</div>
            <div class="risk-label-text">Model Confidence</div>
        </div>""", unsafe_allow_html=True)

    with score_col:
        heat_norm = min(heat_idx / 40, 1.0)
        severity = "🔴 Extreme" if heat_norm > 0.85 else "🟠 High" if heat_norm > 0.65 else "🟡 Moderate" if heat_norm > 0.45 else "🟢 Low"
        st.markdown(f"""
        <div class="metric-card" style="margin-bottom:1rem;">
            <div class="metric-value" style="color:#FFB400;">{heat_idx:.1f}</div>
            <div class="metric-unit">Heat Index Score</div>
            <div class="metric-label">🌡️ Temp × Humidity / 100</div>
        </div>""", unsafe_allow_html=True)
        st.markdown(f"**Severity: {severity}**")
        st.progress(heat_norm)
        st.caption("0 (Cool) → 40+ (Extreme)")

    with gauge_col:
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=main_risk_pct,
            delta={"reference":50,"valueformat":".1f"},
            title={"text":"Heat Risk Score","font":{"size":13,"color":pt["font_color"]}},
            number={"suffix":"%","font":{"size":26,"color":rc}},
            gauge={
                "axis":{"range":[0,100],"tickcolor":pt["font_color"],"tickfont":{"color":pt["font_color"]}},
                "bar":{"color":rc,"thickness":0.32},
                "bgcolor":"rgba(0,0,0,0)","bordercolor":"rgba(255,255,255,0.08)",
                "steps":[
                    {"range":[0,35],"color":"rgba(0,220,120,0.12)"},
                    {"range":[35,65],"color":"rgba(255,180,0,0.12)"},
                    {"range":[65,100],"color":"rgba(255,64,64,0.12)"},
                ],
                "threshold":{"line":{"color":"white","width":2},"value":50}
            }
        ))
        fig_gauge.update_layout(height=200,margin=dict(t=30,b=0,l=20,r=20),
            paper_bgcolor="rgba(0,0,0,0)",font=dict(color=pt["font_color"]))
        st.plotly_chart(fig_gauge, use_container_width=True)

    with tree_col:
        tc = "#00DC78"
        tree_classes = MODELS["meta"]["trees_classes"] if MODELS else ["Few (0-50/km2)","Moderate (50-150/km2)","Many (150+/km2)"]
        tree_icon = TREE_EMOJIS.get(tree_label,"🌳")
        st.markdown(f"""
        <div class="metric-card" style="border-color:rgba(0,220,120,0.3);">
            <div style="font-size:2.4rem;">{tree_icon}</div>
            <div class="metric-value" style="color:{tc};font-size:1.1rem;margin-top:0.4rem;">{tree_label}</div>
            <div class="metric-label">Tree Need Prediction</div>
        </div>""", unsafe_allow_html=True)
        # Tree probability donut
        fig_tree_d = go.Figure(go.Pie(
            labels=tree_classes, values=tree_proba, hole=0.6,
            marker_colors=["#00DC78","#00C8FF","#FF6A3D"],
            textinfo="percent", hovertemplate="%{label}: %{percent}<extra></extra>"
        ))
        fig_tree_d.update_layout(height=170,margin=dict(t=5,b=5,l=5,r=5),
            paper_bgcolor="rgba(0,0,0,0)",font=dict(color=pt["font_color"],size=10),
            showlegend=False)
        st.plotly_chart(fig_tree_d, use_container_width=True)

    # ── Risk Probability Breakdown ──
    st.markdown('<div class="section-title">📊 Probability Distribution & Feature Sensitivity</div>', unsafe_allow_html=True)
    chart_c1, chart_c2, chart_c3 = st.columns(3)

    with chart_c1:
        risk_cls = MODELS["meta"]["risk_classes"] if MODELS else ["High","Low","Medium"]
        fig_rp = go.Figure(go.Bar(
            x=risk_cls, y=risk_proba * 100,
            marker_color=["#FF4040","#00DC78","#FFB400"][:len(risk_cls)],
            text=[f"{v:.1f}%" for v in risk_proba*100], textposition="outside",
            marker_line_width=0
        ))
        fig_rp.update_layout(title="Risk Class Probabilities",height=280,
            paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color=pt["font_color"],size=11),
            yaxis=dict(range=[0,115],tickformat=".0f",gridcolor=pt["grid_color"]),
            margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig_rp, use_container_width=True)

    with chart_c2:
        # Feature contribution
        features_disp = ["UHI Score","Temperature","Impervious","NDVI","Green Cover",
                         "Traffic","Night Light","Solar Rad","Building Ht","Pop Density"]
        vals_norm = [uhi_score_v, temperature/48, impervious/100, 1-ndvi_val,
                     1-green_cover/80, traffic_dens, night_light,
                     solar_rad/1000, build_height/80, pop_density/50000]
        contrib_colors = ["#FF4040" if v > 0.55 else "#FFB400" if v > 0.35 else "#00DC78" for v in vals_norm]
        fig_contrib = go.Figure(go.Bar(
            y=features_disp, x=vals_norm, orientation="h",
            marker_color=contrib_colors, marker_line_width=0,
        ))
        fig_contrib.update_layout(title="Feature Risk Contribution",height=280,
            paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color=pt["font_color"],size=10),
            xaxis=dict(range=[0,1.1],gridcolor=pt["grid_color"]),
            margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig_contrib, use_container_width=True)

    with chart_c3:
        # Temp sensitivity
        t_range = np.linspace(20, 48, 50)
        risk_scores = []
        for t in t_range:
            ip = inp_params.copy(); ip["temperature_C"] = t
            _, _, rp, _ = predict_risk(ip, zone_sel, city_sel)
            if len(rp)==3:
                hi_idx = MODELS["meta"]["risk_classes"].index("High") if MODELS else 2
                risk_scores.append(rp[hi_idx]*100)
            else:
                risk_scores.append(rp[1]*100 if len(rp)>1 else 50)
        fig_sens = go.Figure()
        fig_sens.add_trace(go.Scatter(x=t_range, y=risk_scores, fill="tozeroy",
            fillcolor="rgba(255,64,64,0.12)", line=dict(color="#FF6A3D",width=2.5)))
        fig_sens.add_vline(x=temperature, line_dash="dash", line_color="#00C8FF",
            annotation_text=f"Current: {temperature}°C", annotation_font_color="#00C8FF")
        fig_sens.update_layout(title="Sensitivity: Temp vs Risk",height=280,
            paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color=pt["font_color"],size=11),
            xaxis=dict(title="Temperature (°C)",gridcolor=pt["grid_color"]),
            yaxis=dict(title="High Risk %",gridcolor=pt["grid_color"]),
            margin=dict(t=40,b=10,l=10,r=10))
        st.plotly_chart(fig_sens, use_container_width=True)

    # Green cover sensitivity
    g_range = np.linspace(0, 80, 50)
    g_scores = []
    for g in g_range:
        ip = inp_params.copy(); ip["green_cover_pct"] = g
        _, _, rp, _ = predict_risk(ip, zone_sel, city_sel)
        if len(rp)==3:
            hi_idx = MODELS["meta"]["risk_classes"].index("High") if MODELS else 2
            g_scores.append(rp[hi_idx]*100)
        else:
            g_scores.append(rp[1]*100 if len(rp)>1 else 50)
    fig_g = go.Figure()
    fig_g.add_trace(go.Scatter(x=g_range, y=g_scores, fill="tozeroy",
        fillcolor="rgba(0,220,120,0.12)", line=dict(color="#00DC78",width=2.5)))
    fig_g.add_vline(x=green_cover, line_dash="dash", line_color="#FFB400",
        annotation_text=f"Current: {green_cover:.0f}%", annotation_font_color="#FFB400")
    fig_g.update_layout(title="💡 Key Insight: More Green Cover → Lower Heat Risk",height=240,
        paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=pt["font_color"],size=11),
        xaxis=dict(title="Green Cover (%)",gridcolor=pt["grid_color"]),
        yaxis=dict(title="High Risk %",gridcolor=pt["grid_color"]),
        margin=dict(t=45,b=10,l=10,r=10))
    st.plotly_chart(fig_g, use_container_width=True)

    # ── What-If Simulation ──
    if show_whatif:
        st.markdown('<div class="section-title">🔬 What-If Simulation Engine</div>', unsafe_allow_html=True)
        with st.expander("⚙️ Simulate Environmental Changes — Interactive Decision Tool", expanded=True):
            sim_c = st.columns(5)
            with sim_c[0]: sim_temp  = st.slider("🌡️ Sim Temp", 20.0, 48.0, max(20.0, temperature-3), 0.5, key="st")
            with sim_c[1]: sim_green = st.slider("🌿 Sim Green%", 0.0, 80.0, min(80.0, green_cover+10), 0.5, key="sg")
            with sim_c[2]: sim_imp   = st.slider("🏗️ Sim Impervious", 0.0,100.0, max(0.0,impervious-10), 1.0, key="si")
            with sim_c[3]: sim_traf  = st.slider("🚗 Sim Traffic", 0.0, 1.0, max(0.0,traffic_dens-0.15), 0.01, key="str")
            with sim_c[4]: sim_ndvi  = st.slider("🍃 Sim NDVI", 0.0, 1.0, min(1.0,ndvi_val+0.1), 0.01, key="sn")

            sim_params = inp_params.copy()
            sim_params.update({"temperature_C":sim_temp,"green_cover_pct":sim_green,
                                "impervious_surface_pct":sim_imp,"traffic_density":sim_traf,"ndvi":sim_ndvi})
            sim_rl, sim_tl, sim_rp, _ = predict_risk(sim_params, zone_sel, city_sel)
            if len(sim_rp)==3:
                hi_idx = MODELS["meta"]["risk_classes"].index("High") if MODELS else 2
                sim_pct = sim_rp[hi_idx]*100
            else:
                sim_pct = sim_rp[1]*100 if len(sim_rp)>1 else 50

            sim_r1, sim_r2, sim_r3 = st.columns(3)
            with sim_r1:
                fig_cmp = go.Figure()
                ca = "#FF4040" if risk_label=="High" else "#FFB400" if risk_label=="Medium" else "#00DC78"
                cb = "#FF4040" if sim_rl=="High" else "#FFB400" if sim_rl=="Medium" else "#00DC78"
                fig_cmp.add_trace(go.Bar(name="Before",x=["Current"],y=[main_risk_pct],
                    marker_color=ca,text=[f"{main_risk_pct:.1f}%"],textposition="outside",width=0.4))
                fig_cmp.add_trace(go.Bar(name="Simulated",x=["Simulated"],y=[sim_pct],
                    marker_color=cb,text=[f"{sim_pct:.1f}%"],textposition="outside",width=0.4))
                fig_cmp.update_layout(title="Before vs After Risk",height=270,barmode="group",
                    paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color=pt["font_color"]),
                    yaxis=dict(range=[0,115],showgrid=False),
                    legend=dict(orientation="h",y=-0.2),margin=dict(t=40,b=30,l=10,r=10))
                st.plotly_chart(fig_cmp, use_container_width=True)

            with sim_r2:
                delta = main_risk_pct - sim_pct
                dc = "#00DC78" if delta > 0 else "#FF4040"
                direction = "↓ Reduced" if delta > 0 else "↑ Increased"
                verdict = "✅ Effective intervention!" if delta > 5 else "⚠️ Moderate improvement" if delta > 0 else "❌ Revise the plan"
                st.markdown(f"""
                <div style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);
                            border-radius:16px;padding:1.5rem;text-align:center;height:230px;display:flex;
                            flex-direction:column;justify-content:center;">
                    <div style="font-size:0.8rem;color:#5E7897;margin-bottom:0.4rem;">Risk Change</div>
                    <div style="font-family:'Syne',sans-serif;font-size:2.8rem;font-weight:800;color:{dc};">{'+' if delta<0 else ''}{-delta:.1f}%</div>
                    <div style="font-size:0.95rem;color:{dc};font-weight:600;">{direction}</div>
                    <hr style="border-color:rgba(255,255,255,0.07);margin:0.8rem 0;">
                    <div style="font-size:0.77rem;color:#5E7897;">{verdict}</div>
                </div>""", unsafe_allow_html=True)

            with sim_r3:
                labels_r = ["Temp","Green Cover","Impervious","Traffic","NDVI"]
                b_vals = [temperature/48, green_cover/80, impervious/100, traffic_dens, ndvi_val]
                a_vals = [sim_temp/48,    sim_green/80,  sim_imp/100,    sim_traf,      sim_ndvi]
                fig_radar = go.Figure()
                fig_radar.add_trace(go.Scatterpolar(r=b_vals,theta=labels_r,fill="toself",name="Current",
                    fillcolor="rgba(255,64,64,0.15)",line=dict(color="#FF4040",width=2)))
                fig_radar.add_trace(go.Scatterpolar(r=a_vals,theta=labels_r,fill="toself",name="Simulated",
                    fillcolor="rgba(0,220,120,0.15)",line=dict(color="#00DC78",width=2)))
                fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True,showticklabels=False),
                    bgcolor="rgba(0,0,0,0)"),showlegend=True,height=270,
                    paper_bgcolor="rgba(0,0,0,0)",font=dict(color=pt["font_color"]),
                    legend=dict(orientation="h",y=-0.15),margin=dict(t=20,b=30,l=20,r=20))
                st.plotly_chart(fig_radar, use_container_width=True)

    # ── Smart Plantation ──
    st.markdown('<div class="section-title">🌿 Smart Plantation Recommendation Engine</div>', unsafe_allow_html=True)
    plant_c1, plant_c2 = st.columns([1.5, 1])

    with plant_c1:
        if risk_label == "High":
            alert_color, alert_text = "#FF4040", "🔴 High Risk Zone — Urgent Planting Required"
            plants = [
                ("🎋","Bamboo","Fast-growing urban cooler (8–10m/yr)","Reduces ambient temp by 4–6°C, absorbs 35% more CO₂ than hardwood trees","#00DC78"),
                ("🌳","Peepal (Ficus religiosa)","24/7 oxygen production","Releases O₂ even at night; shade reduces surface temp by 8°C","#00C8FF"),
                ("🌿","Neem (Azadirachta indica)","Air purification + pollution control","Absorbs 4× more CO₂; natural pesticide; thrives in extreme urban heat","#C084FC"),
                ("🌲","Rain Tree (Samanea saman)","Wide canopy urban cooling","30m canopy diameter; reduces urban heat island intensity by 3–5°C","#FFB400"),
            ]
        elif risk_label == "Medium":
            alert_color, alert_text = "#FFB400", "🟡 Medium Risk Zone — Proactive Planting Advised"
            plants = [
                ("🌴","Arjun (Terminalia arjuna)","Riverbank & road cooler","Excellent at absorbing ground-level heat; 20m tall canopy","#00DC78"),
                ("🌸","Gulmohar (Delonix regia)","Flowering urban canopy","Dense canopy provides 40% shade coverage; attracts biodiversity","#FF9A6C"),
                ("🌱","Moringa (Drumstick tree)","Nutritional + cooling","Fast 3–4m/year growth; drought tolerant; wide urban adaptation","#C084FC"),
                ("🌺","Bottle Brush (Callistemon)","Low-water urban planting","Excellent at reducing heat absorption in paved zones","#00C8FF"),
            ]
        else:
            alert_color, alert_text = "#00DC78", "🟢 Low Risk Zone — Maintain & Enhance Greenery"
            plants = [
                ("🌱","Tulsi (Holy Basil)","Air purifier for residential zones","Kills airborne bacteria; reduces microclimate temp; zero water waste","#00DC78"),
                ("🐍","Snake Plant (Sansevieria)","Indoor-outdoor air quality champion","Absorbs CO₂ at night; removes formaldehyde; minimal care required","#00C8FF"),
                ("🌺","Jasmine (Jasminum)","Aesthetic & fragrant urban green","Improves mental wellbeing; attracts pollinators; good for walls","#F472B6"),
                ("🌸","Aloe Vera","Multi-purpose succulent cooler","Reduces surface temp by 2°C; medicinal use; ultra-low water use","#FFB400"),
            ]
        st.markdown(f"""
        <div style="background:rgba(255,255,255,0.03);border:1px solid {alert_color}44;
                    border-radius:12px;padding:0.8rem 1rem;margin-bottom:1rem;">
            <div style="color:{alert_color};font-weight:600;font-size:0.9rem;">{alert_text}</div>
        </div>""", unsafe_allow_html=True)
        for icon, name, short, desc, clr in plants:
            st.markdown(f"""
            <div class="plant-card">
                <div class="plant-icon">{icon}</div>
                <div>
                    <div class="plant-name" style="color:{clr};">{name}</div>
                    <div class="plant-desc">{short}</div>
                    <div class="plant-impact">💡 {desc}</div>
                </div>
            </div>""", unsafe_allow_html=True)

    with plant_c2:
        cats = ["CO₂ Absorption","Cooling Effect","O₂ Output","Water Retention","Air Quality"]
        cur_v = [max(10,min(100,int(green_cover*1.4))) for _ in cats]
        imp_v = [min(100, v+int((55-green_cover)*0.9)) for v in cur_v]
        fig_impact = go.Figure()
        fig_impact.add_trace(go.Bar(name="Current",x=cats,y=cur_v,marker_color="#3D5166",opacity=0.8))
        fig_impact.add_trace(go.Bar(name="After Planting",x=cats,y=imp_v,marker_color="#00DC78",opacity=0.85))
        fig_impact.update_layout(barmode="group",height=260,title="Projected Ecosystem Impact",
            paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color=pt["font_color"],size=10),
            yaxis=dict(title="Score",gridcolor=pt["grid_color"]),
            legend=dict(orientation="h",y=-0.22),margin=dict(t=40,b=30,l=10,r=10))
        st.plotly_chart(fig_impact, use_container_width=True)
        st.markdown(f"""
        <div class="impact-box">
            <div class="impact-title">🌍 Sustainability Impact Projections</div>
            <div class="impact-item">🌡️ +20% green → <b>2.4–4.8°C cooler</b></div>
            <div class="impact-item">🌬️ 1% green cover → <b>AQI drops ~1.8 units</b></div>
            <div class="impact-item">💧 Urban forests retain <b>40% more rainwater</b></div>
            <div class="impact-item">🌳 City needs ~<b>{max(0,500-int(green_cover*10)):,} more trees</b></div>
            <div class="impact-item">💰 Trees save <b>USD 2.7M/yr</b> per 1,000 in health costs</div>
        </div>""", unsafe_allow_html=True)

    # ── AI Tree Recommendations from CSV ──
    recommended = recommend_trees_csv(temperature, humidity, green_cover, aqi_data["aqi"])
    if recommended is not None and len(recommended) > 0:
        st.markdown('<div class="section-title">🌳 AI-Powered Tree Recommendations (Data-Driven)</div>', unsafe_allow_html=True)
        t_cols = st.columns(len(recommended))
        for col, (_, row) in zip(t_cols, recommended.iterrows()):
            with col:
                st.markdown(f"""
                <div class="metric-card" style="border-color:rgba(0,220,120,0.3);text-align:left;">
                    <div style="font-family:'Syne',sans-serif;font-size:0.95rem;font-weight:700;color:#00DC78;margin-bottom:0.5rem;">{row['tree_name']}</div>
                    <div style="font-size:0.7rem;color:#5E7897;margin-bottom:0.7rem;">Score: <b>{row['score']:.1f}</b></div>
                    <div style="border-left:2px solid #00DC78;padding-left:0.7rem;font-size:0.78rem;color:#8AA0BC;line-height:1.9;">
                        🫁 O₂: {row['oxygen_kg_per_year']} kg/yr<br>
                        🌡️ Cooling: {row['cooling_score']}/10<br>
                        📈 Growth: {row['growth_rate']}/10<br>
                        💨 Pollution: {row['pollution_control_score']}/10<br>
                        🌳 Space: {row['space_m']}m²
                    </div>
                </div>""", unsafe_allow_html=True)

    # ── Carbon Offset ──
    if show_carbon:
        st.markdown('<div class="section-title">🌱 Carbon Offset & Sustainability Calculator</div>', unsafe_allow_html=True)
        ca_c1, ca_c2 = st.columns([1, 2])
        with ca_c1:
            area_km2 = st.slider("🏙️ City Area (km²)", 50, 2000, 500, 50)
            carbon = carbon_offset_calc(green_cover, area_km2)
            carbon_future = carbon_offset_calc(min(80, green_cover+20), area_km2)
            st.markdown(f"""
            <div class="carbon-card">
                <div style="font-size:0.85rem;font-weight:600;color:#00DC78;margin-bottom:0.8rem;">
                    🌿 {green_cover:.0f}% green of {area_km2} km²
                </div>
                <table style="width:100%;font-size:0.82rem;color:#8AA0BC;border-collapse:collapse;">
                <tr><td style="padding:0.25rem 0;">🌳 Trees</td><td style="color:#00DC78;font-weight:600;">{carbon['trees']:,}</td></tr>
                <tr><td style="padding:0.25rem 0;">🌫️ CO₂/yr</td><td style="color:#00DC78;font-weight:600;">{carbon['co2_tonnes']:,}t</td></tr>
                <tr><td style="padding:0.25rem 0;">🚗 Cars offset</td><td style="color:#00DC78;font-weight:600;">{carbon['cars_offset']:,}</td></tr>
                <tr><td style="padding:0.25rem 0;">✈️ Flights</td><td style="color:#00DC78;font-weight:600;">{carbon['flights_offset']:,}</td></tr>
                <tr><td style="padding:0.25rem 0;">⚡ Energy</td><td style="color:#00DC78;font-weight:600;">{carbon['energy_mwh']:,} MWh</td></tr>
                <tr><td style="padding:0.25rem 0;">💵 Value</td><td style="color:#00DC78;font-weight:600;">USD {carbon['money_usd']:,}</td></tr>
                </table>
                <div style="margin-top:0.8rem;padding:0.6rem;background:rgba(0,220,120,0.08);border-radius:8px;font-size:0.76rem;color:#00DC78;">
                    💡 +20% green → <b>{carbon_future['co2_tonnes'] - carbon['co2_tonnes']:,}t more CO₂/yr</b> absorbed
                    = {carbon_future['cars_offset'] - carbon['cars_offset']:,} fewer cars
                </div>
            </div>""", unsafe_allow_html=True)
        with ca_c2:
            g_range = np.linspace(2, 80, 50)
            co2_vals  = [carbon_offset_calc(g, area_km2)["co2_tonnes"] for g in g_range]
            cars_vals = [carbon_offset_calc(g, area_km2)["cars_offset"] for g in g_range]
            fig_carbon = go.Figure()
            fig_carbon.add_trace(go.Scatter(x=g_range,y=co2_vals,fill="tozeroy",
                fillcolor="rgba(0,220,120,0.12)",line=dict(color="#00DC78",width=2.5),
                name="CO₂ (tonnes/yr)",yaxis="y1"))
            fig_carbon.add_trace(go.Scatter(x=g_range,y=cars_vals,
                line=dict(color="#00C8FF",width=2,dash="dash"),
                name="Cars Equivalent",yaxis="y2"))
            fig_carbon.add_vline(x=green_cover,line_dash="dash",line_color="#FFB400",
                annotation_text=f"Current: {green_cover:.0f}%",annotation_font_color="#FFB400")
            fig_carbon.update_layout(title="Carbon Offset vs Green Cover",height=300,
                paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=pt["font_color"],size=11),
                xaxis=dict(title="Green Cover (%)",gridcolor=pt["grid_color"]),
                yaxis=dict(title="CO₂ (tonnes/yr)",gridcolor=pt["grid_color"]),
                yaxis2=dict(title="Cars Equiv.",overlaying="y",side="right",showgrid=False),
                legend=dict(orientation="h",y=-0.2),margin=dict(t=40,b=30,l=10,r=10))
            st.plotly_chart(fig_carbon, use_container_width=True)

    # ── Sustainability Insights ──
    st.markdown('<div class="section-title">📢 Sustainability Impact Insights</div>', unsafe_allow_html=True)
    ins_cols = st.columns(3)
    for col, (icon, title, msg, clr) in zip(ins_cols, [
        ("🌿","Green Cover Effect",
         f"Increasing green cover from <b>{green_cover:.0f}%</b> to <b>{min(80,green_cover+20):.0f}%</b> could reduce local temperature by <b>2.4–4.8°C</b> and cut heat risk by ~25–35%.",
         "#00DC78"),
        ("🚗","Traffic Management",
         f"Reducing traffic from <b>{traffic_dens:.2f}</b> to <b>{max(0,traffic_dens-0.3):.2f}</b> via carpooling & EVs would cut anthropogenic heat by <b>18–24%</b> and NOₓ by <b>40%</b>.",
         "#00C8FF"),
        ("🏙️","Urban Planning",
         "Cool roofs + permeable pavements + vertical gardens in dense zones can lower urban heat island intensity by <b>3–5°C</b>.",
         "#C084FC"),
    ]):
        with col:
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);
                        border-radius:16px;padding:1.4rem;height:100%;">
                <div style="font-size:1.8rem;margin-bottom:0.7rem;">{icon}</div>
                <div style="font-family:'Syne',sans-serif;font-size:0.95rem;font-weight:700;color:{clr};margin-bottom:0.6rem;">{title}</div>
                <div style="font-size:0.82rem;color:#7A90A8;line-height:1.7;">{msg}</div>
            </div>""", unsafe_allow_html=True)

    # ── Export Report ──
    st.markdown('<div class="section-title">📄 Export Full Analysis Report</div>', unsafe_allow_html=True)
    exp_c1, exp_c2 = st.columns([2.5, 1])
    with exp_c1:
        st.markdown("""
        <div style="background:rgba(0,200,255,0.07);border:1px solid rgba(0,200,255,0.2);
                    border-radius:14px;padding:1rem 1.3rem;font-size:0.88rem;color:#7A90A8;line-height:1.7;">
            📄 Download a complete HTML report including: 19-Feature Risk Assessment, Live Weather,
            AQI Data, Carbon Offset Calculator, Plantation Recommendations, and Sustainability Insights.
            Opens offline in any browser.
        </div>""", unsafe_allow_html=True)
    with exp_c2:
        report_bytes = generate_report(city_sel, inp_params, risk_label, risk_proba,
                                        tree_label, tree_proba, weather, aqi_data,
                                        carbon, 500)
        fname = f"UHI_Nexus_{city_sel}_{datetime.now().strftime('%Y%m%d_%H%M')}.html"
        st.download_button("⬇️ Download HTML Report", data=report_bytes,
            file_name=fname, mime="text/html", use_container_width=True)


# ═══════════════════════════════════════════════════════════
#  TAB 2 — NASA HEAT MAP
# ═══════════════════════════════════════════════════════════
with tab_map:
    st.markdown('<div class="section-title">🛰️ NASA GIBS Land Surface Temperature + AI Risk Overlay</div>', unsafe_allow_html=True)
    map_info = st.columns([2, 1])
    with map_info[1]:
        st.markdown(f"""
        <div class="metric-card" style="margin-bottom:1rem;">
            <div class="metric-value" style="color:{'#FF4040' if risk_label=='High' else '#FFB400' if risk_label=='Medium' else '#00DC78'};">
                {RISK_EMOJIS[risk_label]} {risk_label}
            </div>
            <div class="metric-label">Current Risk — {city_sel}</div>
        </div>
        <div style="font-size:0.8rem;color:#5E7897;line-height:1.9;padding:0.8rem;
                    background:rgba(255,255,255,0.03);border-radius:10px;border:1px solid rgba(255,255,255,0.07);">
            🛰️ <b>NASA GIBS</b> MODIS Terra Land Surface Temperature (2024 data)<br>
            🔴 Red circles = High heat risk zones<br>
            🟡 Yellow circles = Medium risk zones<br>
            🟢 Green circles = Low risk zones<br>
            ⭐ Star marker = selected city<br>
            🔵 Small dots = other cities<br><br>
            <i style="color:#3D5166;">Circle size = risk probability magnitude</i>
        </div>""", unsafe_allow_html=True)
    with map_info[0]:
        st.info("ℹ️ Map uses NASA GIBS MODIS LST overlay (free, no API key). Toggle layers using the layer control on the map.")
    folium_map = build_nasa_map(lat, lon, risk_label, risk_proba, inp_params, city_sel)
    st_folium(folium_map, width=None, height=560, returned_objects=[])


# ═══════════════════════════════════════════════════════════
#  TAB 3 — DATASET EXPLORER
# ═══════════════════════════════════════════════════════════
with tab_dataset:
    st.markdown('<div class="section-title">📊 Dataset Explorer — Urban Heat Island Data</div>', unsafe_allow_html=True)
    if DF is None:
        st.warning("⚠️ Place `uhi_dataset.csv` in the app folder to enable Dataset Analysis.")
    else:
        pt = ptheme()
        st.markdown(f"**Shape:** {DF.shape[0]:,} rows × {DF.shape[1]} columns")
        ds_t1, ds_t2, ds_t3, ds_t4, ds_t5 = st.tabs(["📋 Overview","🌡️ Temperature","🌿 Green & NDVI","🏙️ City Analysis","📐 Correlations"])

        with ds_t1:
            st.dataframe(DF.head(25), use_container_width=True)
            col_s1, col_s2 = st.columns(2)
            with col_s1:
                st.markdown("**Basic Statistics**")
                st.dataframe(DF.describe().round(2), use_container_width=True)
            with col_s2:
                st.markdown("**Missing Values**")
                mv = DF.isnull().sum().reset_index()
                mv.columns = ["Column","Missing"]
                st.dataframe(mv, use_container_width=True, hide_index=True)

        with ds_t2:
            fig_th = px.histogram(DF, x="temperature_C", color="heat_risk",
                color_discrete_map=RISK_COLORS, nbins=40, height=360,
                labels={"temperature_C":"Temperature (°C)"},
                title="🌡️ Temperature Distribution by Heat Risk",
                barmode="overlay", opacity=0.7, template=pt["template"])
            fig_th.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font=dict(color=pt["font_color"]))
            st.plotly_chart(fig_th, use_container_width=True)
            fig_tv = px.violin(DF, x="heat_risk", y="temperature_C", color="heat_risk",
                color_discrete_map=RISK_COLORS, height=360, box=True,
                title="🎻 Temperature Violin by Risk Level", template=pt["template"])
            fig_tv.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font=dict(color=pt["font_color"]))
            st.plotly_chart(fig_tv, use_container_width=True)

        with ds_t3:
            sample = DF.sample(min(800,len(DF)), random_state=1)
            sample["ndvi"] = sample["ndvi"].clip(lower=0)
            fig_scatter = px.scatter(sample, x="green_cover_pct", y="uhi_score",
                color="heat_risk", size="ndvi", color_discrete_map=RISK_COLORS,
                height=400, title="🌿 Green Cover vs UHI Score (sized by NDVI)",
                labels={"green_cover_pct":"Green Cover %","uhi_score":"UHI Score","ndvi":"NDVI","heat_risk":"Risk"},
                template=pt["template"])
            fig_scatter.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font=dict(color=pt["font_color"]))
            st.plotly_chart(fig_scatter, use_container_width=True)

            fig_ndvi = px.box(DF, x="heat_risk", y="ndvi", color="heat_risk",
                color_discrete_map=RISK_COLORS, height=340, title="🍃 NDVI Distribution by Risk Level",
                template=pt["template"])
            fig_ndvi.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font=dict(color=pt["font_color"]))
            st.plotly_chart(fig_ndvi, use_container_width=True)

        with ds_t4:
            city_risk = DF.groupby(["city","heat_risk"]).size().reset_index(name="count")
            fig_city = px.bar(city_risk, x="city", y="count", color="heat_risk",
                color_discrete_map=RISK_COLORS, height=380, barmode="stack",
                labels={"count":"Count","city":"City","heat_risk":"Risk Level"},
                title="🏙️ Risk Distribution by City", template=pt["template"])
            fig_city.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font=dict(color=pt["font_color"]))
            st.plotly_chart(fig_city, use_container_width=True)

            agg = DF.groupby("city").agg(
                avg_temp=("temperature_C","mean"), avg_uhi=("uhi_score","mean"),
                avg_green=("green_cover_pct","mean"),
                high_pct=("heat_risk", lambda x: (x=="High").sum()/len(x))
            ).reset_index().round(2)
            st.dataframe(agg, use_container_width=True, hide_index=True)

        with ds_t5:
            corr = DF.select_dtypes(include=np.number).corr()
            fig_corr = px.imshow(corr, color_continuous_scale="RdYlGn", height=600,
                title="📐 Correlation Matrix", text_auto=".2f", template=pt["template"])
            fig_corr.update_layout(paper_bgcolor="rgba(0,0,0,0)",font=dict(color=pt["font_color"],size=9))
            st.plotly_chart(fig_corr, use_container_width=True)


# ═══════════════════════════════════════════════════════════
#  TAB 4 — MODEL PERFORMANCE
# ═══════════════════════════════════════════════════════════
with tab_model:
    st.markdown('<div class="section-title">📈 Model Performance Dashboard</div>', unsafe_allow_html=True)
    pt = ptheme()

    if MODELS:
        meta = MODELS["meta"]
        st.success(f"✅ Real models loaded — Risk: **{meta['best_risk_model']}** ({meta['test_accuracy_risk']:.2%} acc, {meta['test_f1_risk']:.2%} F1)  |  Trees: **{meta['best_trees_model']}**")

    # KPI row
    demo_best = {"accuracy":0.9987,"f1":0.9987,"precision":0.999,"recall":0.9987}
    kpi_cols = st.columns(4)
    for col, (lbl, val, clr) in zip(kpi_cols, [
        ("🎯 Test Accuracy",  f"{demo_best['accuracy']:.2%}", "#00DC78"),
        ("📐 F1 Score",        f"{demo_best['f1']:.2%}",       "#00C8FF"),
        ("🔬 Precision",       f"{demo_best['precision']:.2%}","#C084FC"),
        ("📡 Recall",          f"{demo_best['recall']:.2%}",   "#FFB400"),
    ]):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value" style="color:{clr};">{val}</div>
                <div class="metric-label">{lbl}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    mt1, mt2 = st.tabs(["📊 Model Comparison","🔑 Feature Importance"])

    with mt1:
        demo_results = {
            "Decision Tree":       {"accuracy":0.9987,"f1":0.9987,"precision":0.999,"recall":0.9987},
            "Random Forest":       {"accuracy":0.968, "f1":0.967, "precision":0.970,"recall":0.968},
            "Gradient Boosting":   {"accuracy":0.955, "f1":0.954, "precision":0.956,"recall":0.955},
            "XGBoost":             {"accuracy":0.950, "f1":0.949, "precision":0.952,"recall":0.950},
            "Logistic Regression": {"accuracy":0.847, "f1":0.845, "precision":0.849,"recall":0.847},
        }
        names = list(demo_results.keys())
        metrics_list = ["accuracy","f1","precision","recall"]
        colors_m = ["#FF6A3D","#00C8FF","#C084FC","#FFB400"]

        fig_perf = go.Figure()
        for metric, clr in zip(metrics_list, colors_m):
            fig_perf.add_trace(go.Bar(
                name=metric.capitalize(), x=names,
                y=[demo_results[n][metric]*100 for n in names],
                marker_color=clr, opacity=0.85, marker_line_width=0,
                text=[f"{demo_results[n][metric]*100:.1f}%" for n in names],
                textposition="outside"
            ))
        fig_perf.update_layout(barmode="group",height=420,
            title="🏆 Model Comparison — All Metrics",
            yaxis=dict(range=[75,105],tickformat=".0f",gridcolor=pt["grid_color"]),
            paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color=pt["font_color"]),
            legend=dict(orientation="h",y=-0.15))
        st.plotly_chart(fig_perf, use_container_width=True)

        # Radar
        fig_radar_m = go.Figure()
        radar_cols = ["#FF6A3D","#00DC78","#FFB400","#00C8FF","#C084FC"]
        cats_r = ["Accuracy","F1","Precision","Recall"]
        for (name, data), clr in zip(demo_results.items(), radar_cols):
            vals = [data[k.lower()]*100 for k in cats_r]
            fig_radar_m.add_trace(go.Scatterpolar(
                r=vals+[vals[0]], theta=cats_r+[cats_r[0]],
                fill="toself", name=name, line_color=clr, opacity=0.7
            ))
        fig_radar_m.update_layout(
            polar=dict(radialaxis=dict(visible=True,range=[80,102],tickformat=".0f",
                gridcolor="rgba(255,255,255,0.08)")),
            height=450, paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color=pt["font_color"]), title="🕸️ Model Performance Radar"
        )
        st.plotly_chart(fig_radar_m, use_container_width=True)

    with mt2:
        fi_path = os.path.join(ARTIFACT_DIR, "feature_importances.csv")
        if MODELS and os.path.exists(fi_path):
            fi = pd.read_csv(fi_path, index_col=0).sort_values("importance", ascending=False)
            fig_fi = px.bar(fi.reset_index(), x="index", y="importance",
                color="importance", color_continuous_scale=["#00C8FF","#FFB400","#FF4040"],
                height=380, labels={"index":"Feature","importance":"Importance"},
                title="🔑 Feature Importance (Real Model)", template=pt["template"])
        else:
            demo_fi = pd.DataFrame({
                "Feature":["uhi_score","temperature_C","impervious_surface_pct","ndvi","green_cover_pct",
                           "traffic_density","night_light_index","solar_radiation_Wm2","tree_score",
                           "population_density_per_km2","humidity_pct","building_height_m",
                           "road_density","albedo","wind_speed_ms"],
                "Importance":[0.22,0.18,0.12,0.10,0.09,0.07,0.06,0.05,0.04,0.035,0.03,0.02,0.015,0.01,0.008],
            })
            fig_fi = px.bar(demo_fi, x="Feature", y="Importance",
                color="Importance", color_continuous_scale=["#00C8FF","#FFB400","#FF4040"],
                height=380, title="🔑 Feature Importance (Representative)", template=pt["template"])
        fig_fi.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color=pt["font_color"]),showlegend=False)
        fig_fi.update_xaxes(tickangle=-40)
        st.plotly_chart(fig_fi, use_container_width=True)


# ═══════════════════════════════════════════════════════════
#  TAB 5 — CITY COMPARISON
# ═══════════════════════════════════════════════════════════
with tab_compare:
    st.markdown('<div class="section-title">🏙️ City vs City Heat Risk Comparison</div>', unsafe_allow_html=True)
    if not show_compare:
        st.info("Enable City Comparison in the sidebar settings.")
    else:
        pt = ptheme()
        with st.expander("🔍 Manual Scenario Comparison", expanded=True):
            cp = st.columns(2)
            with cp[0]:
                st.markdown("#### 🅰️ City A")
                ca_cols = st.columns(2)
                with ca_cols[0]:
                    city_a = st.selectbox("City A", CITY_OPTS, index=0, key="city_a")
                    zone_a = st.selectbox("Zone A", ZONE_OPTS, key="zone_a")
                with ca_cols[1]:
                    temp_a   = st.slider("🌡️ Temp A",  20.0, 48.0, temperature, 0.5, key="ta")
                    green_a  = st.slider("🌿 Green A",  0.0, 80.0, green_cover, 0.5, key="ga")
                imp_a    = st.slider("🏗️ Impervious A", 0.0,100.0, impervious, 1.0, key="ia")
                ndvi_a   = st.slider("🍃 NDVI A", 0.0, 1.0, ndvi_val, 0.01, key="na")
                uhi_a    = st.slider("🏙️ UHI Score A", 0.0,1.0, uhi_score_v, 0.01, key="ua")
                traf_a   = st.slider("🚗 Traffic A", 0.0, 1.0, traffic_dens, 0.01, key="tra")
                hum_a    = st.slider("💧 Humidity A", 20.0,95.0, humidity, 1.0, key="ha")
            with cp[1]:
                st.markdown("#### 🅱️ City B")
                cb_cols = st.columns(2)
                with cb_cols[0]:
                    city_b = st.selectbox("City B", CITY_OPTS, index=2, key="city_b")
                    zone_b = st.selectbox("Zone B", ZONE_OPTS, key="zone_b")
                with cb_cols[1]:
                    temp_b   = st.slider("🌡️ Temp B",  20.0, 48.0, 29.0, 0.5, key="tb")
                    green_b  = st.slider("🌿 Green B",  0.0, 80.0, 35.0, 0.5, key="gb")
                imp_b    = st.slider("🏗️ Impervious B", 0.0,100.0, 45.0, 1.0, key="ib")
                ndvi_b   = st.slider("🍃 NDVI B", 0.0, 1.0, 0.55, 0.01, key="nb")
                uhi_b    = st.slider("🏙️ UHI Score B", 0.0,1.0, 0.30, 0.01, key="ub")
                traf_b   = st.slider("🚗 Traffic B", 0.0, 1.0, 0.35, 0.01, key="trb")
                hum_b    = st.slider("💧 Humidity B", 20.0,95.0, 55.0, 1.0, key="hb")

            base_inp = {"wind_speed_ms":3.5,"elevation_m":50,"dist_water_km":8,
                        "building_height_m":15,"road_density":0.5,"solar_radiation_Wm2":600,
                        "night_light_index":0.4,"tree_score":50,"albedo":0.25,
                        "population_density_per_km2":8000}
            inp_a = {**base_inp,"temperature_C":temp_a,"humidity_pct":hum_a,"traffic_density":traf_a,
                     "green_cover_pct":green_a,"impervious_surface_pct":imp_a,"ndvi":ndvi_a,"uhi_score":uhi_a}
            inp_b = {**base_inp,"temperature_C":temp_b,"humidity_pct":hum_b,"traffic_density":traf_b,
                     "green_cover_pct":green_b,"impervious_surface_pct":imp_b,"ndvi":ndvi_b,"uhi_score":uhi_b}

            rl_a, _, rp_a, _ = predict_risk(inp_a, zone_a, city_a)
            rl_b, _, rp_b, _ = predict_risk(inp_b, zone_b, city_b)

            if len(rp_a)==3:
                hi_idx2 = MODELS["meta"]["risk_classes"].index("High") if MODELS else 2
                med_idx2 = MODELS["meta"]["risk_classes"].index("Medium") if MODELS else 1
                pct_a = (rp_a[hi_idx2] if rl_a=="High" else rp_a[med_idx2] if rl_a=="Medium" else rp_a[0]) * 100
                pct_b = (rp_b[hi_idx2] if rl_b=="High" else rp_b[med_idx2] if rl_b=="Medium" else rp_b[0]) * 100
            else:
                pct_a = rp_a[1]*100 if len(rp_a)>1 else 50
                pct_b = rp_b[1]*100 if len(rp_b)>1 else 50

            # Results
            v_cols = st.columns(2)
            for vc, cn, rl, pct in [(v_cols[0],city_a,rl_a,pct_a),(v_cols[1],city_b,rl_b,pct_b)]:
                with vc:
                    clr = "#FF4040" if rl=="High" else "#FFB400" if rl=="Medium" else "#00DC78"
                    st.markdown(f"""
                    <div style="background:rgba(255,255,255,0.04);border:1.5px solid {clr}44;
                                border-radius:16px;padding:1.4rem;text-align:center;margin-top:1rem;">
                        <div style="font-size:0.85rem;color:#5E7897;margin-bottom:0.3rem;">{cn} · {zone_b if cn==city_b else zone_a}</div>
                        <div style="font-family:'Syne',sans-serif;font-size:1.3rem;font-weight:800;color:{clr};">{RISK_EMOJIS[rl]} {rl.upper()} RISK</div>
                        <div style="font-family:'Syne',sans-serif;font-size:2.4rem;font-weight:800;color:{clr};margin:0.3rem 0;">{pct:.1f}%</div>
                    </div>""", unsafe_allow_html=True)

            # Comparison chart
            params_cmp = ["Temp/48","Green/80","Impervious","Traffic","NDVI","UHI Score"]
            vals_a_n   = [temp_a/48, green_a/80, imp_a/100, traf_a, ndvi_a, uhi_a]
            vals_b_n   = [temp_b/48, green_b/80, imp_b/100, traf_b, ndvi_b, uhi_b]
            ca_clr = "#FF4040" if rl_a=="High" else "#FFB400" if rl_a=="Medium" else "#00DC78"
            cb_clr = "#FF4040" if rl_b=="High" else "#FFB400" if rl_b=="Medium" else "#00DC78"
            fig_cmp_bar = go.Figure()
            fig_cmp_bar.add_trace(go.Bar(name=city_a,x=params_cmp,y=vals_a_n,marker_color=ca_clr,opacity=0.85))
            fig_cmp_bar.add_trace(go.Bar(name=city_b,x=params_cmp,y=vals_b_n,marker_color=cb_clr,opacity=0.85))
            fig_cmp_bar.update_layout(barmode="group",height=320,title="Parameter Comparison (Normalized 0–1)",
                paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=pt["font_color"],size=11),
                yaxis=dict(range=[0,1.2],gridcolor=pt["grid_color"]),
                legend=dict(orientation="h",y=-0.2),margin=dict(t=40,b=30,l=10,r=10))
            st.plotly_chart(fig_cmp_bar, use_container_width=True)

            winner = city_a if pct_a < pct_b else city_b
            diff = abs(pct_a - pct_b)
            st.markdown(f"""
            <div style="background:rgba(0,200,255,0.08);border:1px solid rgba(0,200,255,0.25);
                        border-radius:12px;padding:1rem;text-align:center;font-size:0.9rem;color:#8AA0BC;">
                🏆 <b style="color:#00C8FF;">{winner}</b> has <b>{diff:.1f}% lower heat risk</b> under current parameters.
                {'Consider adopting ' + winner + "'s green cover and traffic strategies for the other city." if diff > 5 else "Both cities face similar risk — coordinated regional intervention recommended."}
            </div>""", unsafe_allow_html=True)

        # Real-time weather comparison
        with st.expander("🌦️ Live Weather Comparison (Two Cities)", expanded=False):
            rt1, rt2 = st.columns(2)
            with rt1:
                rt_city_a = st.selectbox("Live City A", CITY_OPTS, index=0, key="rt_ca")
                rlat_a, rlon_a = CITY_COORDS[rt_city_a]
                rw_a = get_weather(rlat_a, rlon_a, rt_city_a)
                st.markdown(f"""
                <div class="weather-widget">
                    <div style="font-size:0.78rem;color:#5E7897;">{rt_city_a} · {rw_a['time']}</div>
                    <div class="weather-temp">{rw_a['temp']}°C</div>
                    <div class="weather-desc">{rw_a['desc']}</div>
                    <div class="weather-detail">💧{rw_a['humidity']}% | 🌬️{rw_a['wind']}km/h | 🌡️Feels {rw_a['feels']}°C</div>
                </div>""", unsafe_allow_html=True)
            with rt2:
                rt_city_b = st.selectbox("Live City B", CITY_OPTS, index=3, key="rt_cb")
                rlat_b, rlon_b = CITY_COORDS[rt_city_b]
                rw_b = get_weather(rlat_b, rlon_b, rt_city_b)
                st.markdown(f"""
                <div class="weather-widget">
                    <div style="font-size:0.78rem;color:#5E7897;">{rt_city_b} · {rw_b['time']}</div>
                    <div class="weather-temp">{rw_b['temp']}°C</div>
                    <div class="weather-desc">{rw_b['desc']}</div>
                    <div class="weather-detail">💧{rw_b['humidity']}% | 🌬️{rw_b['wind']}km/h | 🌡️Feels {rw_b['feels']}°C</div>
                </div>""", unsafe_allow_html=True)
            # Side by side bar
            params_rw = ["Temp (°C)","Humidity (%)","Wind (km/h)","Feels (°C)"]
            vals_rwa = [rw_a["temp"],rw_a["humidity"],rw_a["wind"],rw_a["feels"]]
            vals_rwb = [rw_b["temp"],rw_b["humidity"],rw_b["wind"],rw_b["feels"]]
            fig_rw = go.Figure()
            fig_rw.add_trace(go.Bar(name=rt_city_a,x=params_rw,y=vals_rwa,marker_color="#FF6A3D",opacity=0.85))
            fig_rw.add_trace(go.Bar(name=rt_city_b,x=params_rw,y=vals_rwb,marker_color="#00C8FF",opacity=0.85))
            fig_rw.update_layout(barmode="group",height=300,title="Live Weather Parameter Comparison",
                paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=pt["font_color"],size=11),
                yaxis=dict(gridcolor=pt["grid_color"]),
                legend=dict(orientation="h",y=-0.2),margin=dict(t=40,b=30,l=10,r=10))
            st.plotly_chart(fig_rw, use_container_width=True)


# ══════════════════════════════════════════════
#  FOOTER
# ══════════════════════════════════════════════
st.markdown(f"""
<div class="footer-bar">
    🌆 <b>UHI Nexus Intelligence Platform v3.0</b> &nbsp;·&nbsp;
    19-Feature Dual-Model ML (Decision Tree + Gradient Boosting) &nbsp;·&nbsp;
    NASA GIBS MODIS LST · Open-Meteo Weather & AQI · Folium Maps &nbsp;·&nbsp;
    🌿 Built for Urban Planning, Climate Action & Sustainability &nbsp;·&nbsp;
    {datetime.now().strftime("%d %B %Y, %H:%M")}
</div>
""", unsafe_allow_html=True)