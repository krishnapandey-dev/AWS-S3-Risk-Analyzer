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


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/amazon-s3.png", width=64)
    st.title("S3 Risk Platform")
    st.caption("AWS S3 Bucket Risk Intelligence & Optimization")

    st.divider()

    st.subheader("📋 Scoring Model")
    for factor, weight in SCORE_WEIGHTS.items():
        bar = "█" * (weight // 5) + "░" * (8 - weight // 5)
        st.markdown(f"`+{weight:>2}` **{factor}** \n`{bar}`")

    st.divider()
    st.caption("Upload a CSV file to begin analysis.")


# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.title("🛡️ Cloud S3 Risk Intelligence & Optimization Platform")
st.markdown(
    "Analyze AWS S3 bucket configurations to surface **security risks**, "
    "**cost inefficiencies**, and **data reliability issues** — with "
    "actionable, per-bucket recommendations."
)

# ─────────────────────────────────────────────
# FILE UPLOAD
# ─────────────────────────────────────────────
uploaded_file = st.file_uploader(
    "Upload your S3 inventory CSV",
    type=["csv"],
    help="CSV must contain a `Bucket_Name` column plus your S3 configuration fields.",
)

if not uploaded_file:
    st.info("👆 Upload a CSV file to get started.")
    st.stop()

# ─────────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────────
with st.spinner("Analysing buckets…"):
    try:
        df = load_and_process(uploaded_file)
    except ValueError as e:
        st.error(f"❌ {e}")
        st.stop()
    except Exception as e:
        st.error(f"❌ Unexpected error while processing file: {e}")
        st.stop()

counts = df["Risk_Level"].value_counts()

# ─────────────────────────────────────────────
# SUMMARY METRICS
# ─────────────────────────────────────────────
st.subheader("📊 System Overview")

cols = st.columns(5)
avg  = round(df["Risk_Score"].mean(), 1)

with cols[0]: metric_card("Total Buckets",  len(df),                       color="#f8f9fa")
with cols[1]: metric_card("🔴 Critical",    counts.get("Critical", 0),    color="#fdecea")
with cols[2]: metric_card("🟠 High",        counts.get("High",     0),    color="#fef3e2")
with cols[3]: metric_card("🟡 Medium",      counts.get("Medium",   0),    color="#fefce8")
with cols[4]: metric_card("🟢 Low",         counts.get("Low",      0),    color="#eafaf1")

st.markdown("")  # spacing

# System-level verdict
avg_col, verdict_col = st.columns([1, 3])
with avg_col:
    metric_card("Avg Risk Score", f"{avg} / 130", color="#f0f4ff")

with verdict_col:
    if avg > 60:
        st.error("🚨 **Overall system is HIGH RISK.** Immediate optimisation required.")
    elif avg > 35:
        st.warning("⚠️ **System has MODERATE risk.** Several improvements recommended.")
    else:
        st.success("✅ **System is relatively STABLE.** Keep monitoring regularly.")

st.divider()

# ─────────────────────────────────────────────
# CHARTS ROW
# ─────────────────────────────────────────────
st.subheader("📈 Risk Distribution")

chart_col1, chart_col2 = st.columns(2)

# — Bar chart —
with chart_col1:
    ordered = [l for l in RISK_ORDER if l in counts.index]
    fig1, ax1 = plt.subplots(figsize=(5, 3.5))
    bars = ax1.bar(
        ordered,
        [counts[l] for l in ordered],
        color=[RISK_COLORS[l] for l in ordered],
        edgecolor="white",
        linewidth=1.2,
        width=0.55,
    )
    ax1.bar_label(bars, fmt="%d", padding=4, fontsize=10, fontweight="bold")
    ax1.set_title("Bucket Count by Risk Level", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Number of Buckets")
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.set_ylim(0, max(counts.values) * 1.2)
    fig1.tight_layout()
    st.pyplot(fig1)

# — Donut chart —
with chart_col2:
    fig2, ax2 = plt.subplots(figsize=(5, 3.5))
    wedges, texts, autotexts = ax2.pie(
        [counts.get(l, 0) for l in RISK_ORDER],
        labels=None,
        autopct=lambda p: f"{p:.1f}%" if p > 0 else "",
        colors=[RISK_COLORS[l] for l in RISK_ORDER],
        startangle=140,
        wedgeprops={"linewidth": 2, "edgecolor": "white"},
        pctdistance=0.78,
    )
    for at in autotexts:
        at.set_fontsize(9)
        at.set_fontweight("bold")
        at.set_color("white")
    centre = plt.Circle((0, 0), 0.52, fc="white")
    ax2.add_patch(centre)
    ax2.text(0, 0, f"{len(df)}\nBuckets", ha="center", va="center",
             fontsize=11, fontweight="bold", color="#333")
    ax2.set_title("Risk Level Breakdown", fontsize=11, fontweight="bold")
    legend_patches = [mpatches.Patch(color=RISK_COLORS[l], label=l) for l in RISK_ORDER]
    ax2.legend(handles=legend_patches, loc="lower center",
               bbox_to_anchor=(0.5, -0.12), ncol=4, fontsize=9, frameon=False)
    fig2.tight_layout()
    st.pyplot(fig2)

st.divider()

# ─────────────────────────────────────────────
# FULL DATASET (with filters)
# ─────────────────────────────────────────────
st.subheader("🗂️ Bucket Explorer")

filter_col1, filter_col2, search_col = st.columns([1, 1, 2])

with filter_col1:
    level_filter = st.selectbox("Risk Level", ["All"] + RISK_ORDER, key="level_filter")
with filter_col2:
    sort_by = st.selectbox("Sort By", ["Risk_Score ↓", "Risk_Score ↑", "Bucket_Name"], key="sort_by")
with search_col:
    search = st.text_input("🔍 Search bucket name", placeholder="Type to filter…", key="search")

view = df.copy()
if level_filter != "All":
    view = view[view["Risk_Level"] == level_filter]
if search:
    view = view[view["Bucket_Name"].str.contains(search, case=False, na=False)]

sort_map = {
    "Risk_Score ↓": ("Risk_Score", False),
    "Risk_Score ↑": ("Risk_Score", True),
    "Bucket_Name":  ("Bucket_Name", True),
}
col, asc = sort_map[sort_by]
view = view.sort_values(col, ascending=asc)

st.caption(f"Showing **{len(view)}** of **{len(df)}** buckets")

# FIX: Changed .applymap() to .map()
styled = view.style.map(style_risk, subset=["Risk_Level"])
st.dataframe(styled, use_container_width=True, height=320)

st.divider()

# ─────────────────────────────────────────────
# TOP-10 RISK BUCKETS
# ─────────────────────────────────────────────
st.subheader("🔝 Top 10 Riskiest Buckets")

top10 = df.nlargest(10, "Risk_Score")[["Bucket_Name", "Risk_Score", "Risk_Level", "Reasons", "Recommendation"]]

# FIX: Changed .applymap() to .map()
st.dataframe(
    top10.style.map(style_risk, subset=["Risk_Level"]),
    use_container_width=True,
)

st.divider()

# ─────────────────────────────────────────────
# PER-BUCKET EXPLAINABILITY
# ─────────────────────────────────────────────
st.subheader("🔬 Bucket Risk Explainer")

selected = st.selectbox(
    "Select a bucket to inspect",
    df.sort_values("Risk_Score", ascending=False)["Bucket_Name"],
    key="bucket_select",
)
row = df[df["Bucket_Name"] == selected].iloc[0]

exp_col1, exp_col2 = st.columns([2, 3])

with exp_col1:
    st.markdown(f"### {selected}")
    st.markdown(
        f"**Risk Score:** `{row['Risk_Score']} / 130`  \n"
        f"**Risk Level:** {level_badge(row['Risk_Level'])}",
        unsafe_allow_html=True,
    )

    st.markdown("#### Risk Factors")
    factor_map = {
        "Public Access":    (40, "🔓 Public access enabled — critical security exposure"),
        "No Encryption":    (20, "🔐 Encryption disabled — data at rest is unprotected"),
        "Large Size":       (20, "📦 Bucket exceeds 200 GB — review cost efficiency"),
        "Unused Data":      (25, "💤 Data not accessed in 180+ days — potential waste"),
        "No Versioning":    (15, "🗂️ Versioning off — risk of accidental data loss"),
        "Too Many Objects": (10, "📂 High object count — management complexity"),
    }
    reasons = row["Reasons"]
    triggered = [(k, v) for k, v in factor_map.items() if k in reasons]

    if triggered:
        for key, (pts, desc) in triggered:
            st.markdown(f"- **+{pts}** {desc}")
    else:
        st.markdown("✅ No risk factors detected.")

    st.markdown("---")
    st.markdown(f"**💡 Recommendation:** \n{row['Recommendation']}")

with exp_col2:
    labels  = [k for k, _ in factor_map.items() if k in reasons]
    weights = [v[0] for k, v in factor_map.items() if k in reasons]

    if labels:
        fig3, ax3 = plt.subplots(figsize=(6, max(2.5, len(labels) * 0.65)))
        colors_bar = [RISK_COLORS["Critical"] if w >= 25
                      else RISK_COLORS["High"]   if w >= 20
                      else RISK_COLORS["Medium"]  if w >= 15
                      else RISK_COLORS["Low"] for w in weights]
        bars3 = ax3.barh(labels, weights, color=colors_bar, edgecolor="white", height=0.55)
        ax3.bar_label(bars3, fmt="+%d pts", padding=4, fontsize=9, fontweight="bold")
        ax3.set_xlim(0, max(weights) * 1.35)
        ax3.set_title("Score Contribution per Factor", fontsize=10, fontweight="bold")
        ax3.invert_yaxis()
        ax3.spines[["top", "right", "left"]].set_visible(False)
        ax3.tick_params(left=False)
        fig3.tight_layout()
        st.pyplot(fig3)
    else:
        st.success("✅ This bucket has no active risk factors.")

st.divider()

# ─────────────────────────────────────────────
# CRITICAL BUCKETS
# ─────────────────────────────────────────────
critical_df = df[df["Risk_Level"] == "Critical"]
st.subheader(f"🚨 Critical Buckets ({len(critical_df)})")

if critical_df.empty:
    st.success("✅ No critical buckets detected. Great posture!")
else:
    st.error(f"{len(critical_df)} bucket(s) require **immediate attention**.")
    # FIX: Added missing comma and changed .map (syntax fix)
    st.dataframe(
        critical_df[["Bucket_Name", "Risk_Score", "Reasons", "Recommendation"]]
        .sort_values("Risk_Score", ascending=False)
        .style.map(lambda _: f"color:{RISK_COLORS['Critical']};font-weight:600",
           subset=["Risk_Score"]),
        use_container_width=True,
    )

st.divider()

# ─────────────────────────────────────────────
# EXPORT
# ─────────────────────────────────────────────
st.subheader("⬇️ Export Results")

csv_out = df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Full Report as CSV",
    data=csv_out,
    file_name="s3_risk_report.csv",
    mime="text/csv",
)