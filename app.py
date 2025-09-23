import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# Note: Ensure these modules exist in your /modules directory
from modules.risk_engine import calculate_risk, classify
from modules.recommender import recommend

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="S3 Risk Intelligence Platform",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────
RISK_COLORS = {
    "Critical": "#e74c3c",
    "High":     "#e67e22",
    "Medium":   "#f1c40f",
    "Low":      "#2ecc71",
}

RISK_ORDER   = ["Critical", "High", "Medium", "Low"]
SCORE_WEIGHTS = {
    "Public Access":    40,
    "No Encryption":    20,
    "Large Size":       20,
    "Unused Data":      25,
    "No Versioning":    15,
    "Too Many Objects": 10,
}

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_and_process(file) -> pd.DataFrame:
    """Load CSV and compute risk scores (cached per upload)."""
    df = pd.read_csv(file)

    required = {"Bucket_Name"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {missing}")

    df[["Risk_Score", "Reasons"]] = df.apply(
        lambda row: pd.Series(calculate_risk(row)), axis=1
    )
    df["Risk_Level"]      = df["Risk_Score"].apply(classify)
    df["Recommendation"]  = df.apply(recommend, axis=1)
    return df


def level_badge(level: str) -> str:
    color = RISK_COLORS.get(level, "#999")
    return f'<span style="background:{color};color:#fff;padding:2px 10px;border-radius:4px;font-weight:600">{level}</span>'


def metric_card(label: str, value, delta=None, color="#fff"):
    delta_html = f"<p style='margin:0;font-size:0.8rem;color:#aaa'>{delta}</p>" if delta else ""
    st.markdown(
        f"""
        <div style="background:{color};border-radius:10px;padding:16px 20px;text-align:center;
                    box-shadow:0 2px 8px rgba(0,0,0,0.15)">
            <p style="margin:0;font-size:0.85rem;color:#555;font-weight:600;text-transform:uppercase;
                      letter-spacing:0.05em">{label}</p>
            <p style="margin:4px 0 0;font-size:2rem;font-weight:700;color:#111">{value}</p>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

def style_risk(val):
    return f"background-color:{RISK_COLORS.get(val,'#fff')}22;color:{RISK_COLORS.get(val,'#333')};font-weight:600"
