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
