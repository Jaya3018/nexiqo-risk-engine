"""
Nexiqo — Risk Intelligence Engine
Enterprise/operational risk register dashboard: status tracking, risk scoring,
a probability x impact heat matrix, response-strategy breakdown, and an
insight engine — modeled on real Business Risk Consulting deliverables.
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from io import BytesIO
from datetime import datetime

from sample_risk_data import SAMPLE_RISKS, PROB_LABELS, IMPACT_LABELS

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

st.set_page_config(page_title="Nexiqo | Risk Intelligence Engine", layout="wide", page_icon="🛡️")

# Brand palette — matches the Nexiqo site (dark, emerald/amber/red/blue status system)
EMERALD, AMBER, RED, BLUE = "#12E19F", "#FFB020", "#FF5A5A", "#5E90FF"
NAVY_BG = "#05070E"

st.markdown("""
<style>
  .stApp { background-color: #05070E; color: #F0F4FA; }
  h1, h2, h3 { color: #ffffff !important; }
  [data-testid="stMetricValue"] { color: #12E19F; }
  [data-testid="stMetricLabel"] { color: #8C99B3; }
</style>
""", unsafe_allow_html=True)

st.title("🛡️ Nexiqo — Risk Intelligence Engine")
st.caption("Upload a risk register or use the sample dataset for an instant demo — status tracking, scoring, and a live probability × impact matrix.")

# ---------------------------------------------------------------------------
# DATA SOURCE
# ---------------------------------------------------------------------------
mode = st.radio("Data source", ["📁 Sample Risk Register (illustrative)", "⬆️ Upload my own risk register"], horizontal=True)

def score_row(p, i):
    return round((p * i) / 25 * 100)

if mode.startswith("📁"):
    df = pd.DataFrame(SAMPLE_RISKS)
    st.success(f"Loaded sample risk register — {len(df)} risks across {df['category'].nunique()} categories. Illustrative data for demo purposes.")
else:
    with st.expander("ℹ️ Template format"):
        st.write("Excel file, one sheet, columns: `id`, `description`, `category`, `probability` (1-5), `impact` (1-5), `status` (Not Started/In Progress/Closed), `response` (Avoid/Transfer/Mitigate/Accept), `owner`, `impact_category`.")
    uploaded_file = st.file_uploader("Upload your risk register (Excel)", type=["xlsx"])
    if uploaded_file is not None:
        try:
            df = pd.read_excel(uploaded_file)
            required = {"id", "description", "category", "probability", "impact", "status", "response", "owner", "impact_category"}
            missing = required - set(df.columns.str.lower())
            df.columns = df.columns.str.lower()
            if missing:
                st.error(f"Missing required columns: {', '.join(missing)}")
                st.stop()
        except Exception as e:
            st.error(f"Couldn't read the file. Error: {e}")
            st.stop()
    else:
        st.info("👆 Upload a file, or switch to Sample Risk Register above to see the engine in action.")
        st.stop()

df["risk_score"] = df.apply(lambda r: score_row(r["probability"], r["impact"]), axis=1)
df["prob_label"] = df["probability"].map(PROB_LABELS)
df["impact_label"] = df["impact"].map(IMPACT_LABELS)

# ---------------------------------------------------------------------------
# KPI ROW
# ---------------------------------------------------------------------------
total_risks = len(df)
closed = (df["status"] == "Closed").sum()
in_progress = (df["status"] == "In Progress").sum()
not_started = (df["status"] == "Not Started").sum()
active = total_risks - closed
avg_score = round(df["risk_score"].mean())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Risks", total_risks)
c2.metric("Active Risks", active)
c3.metric("Closed", closed)
c4.metric("Average Risk Score", f"{avg_score}/100")

st.divider()

# ---------------------------------------------------------------------------
# ROW 1: Risk Status donut | Average Score gauge | Risk Response bar
# ---------------------------------------------------------------------------
col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("Risk Status")
    status_counts = df["status"].value_counts()
    fig = go.Figure(data=[go.Pie(
        labels=status_counts.index, values=status_counts.values, hole=0.55,
        marker=dict(colors=[RED if s == "Not Started" else AMBER if s == "In Progress" else EMERALD for s in status_counts.index]),
    )])
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        annotations=[dict(text=f"{active}<br>Active", x=0.5, y=0.5, font_size=20, showarrow=False, font_color="#fff")],
        showlegend=True, height=320, margin=dict(t=10, b=10, l=10, r=10),
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Average Risk Score")
    gauge_color = EMERALD if avg_score < 40 else AMBER if avg_score < 70 else RED
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=avg_score,
        number={"suffix": "%", "font": {"color": "#fff", "size": 36}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#8C99B3"},
            "bar": {"color": gauge_color},
            "steps": [
                {"range": [0, 40], "color": "rgba(18,225,159,0.25)"},
                {"range": [40, 70], "color": "rgba(255,176,32,0.25)"},
                {"range": [70, 100], "color": "rgba(255,90,90,0.25)"},
            ],
        },
    ))
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=320, margin=dict(t=30, b=10, l=30, r=30))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Green: within risk appetite (<40). Amber: watch (40-70). Red: exceeds tolerance (70+).")

with col3:
    st.subheader("Risk Response")
    resp_counts = df["response"].value_counts().reindex(["Avoid", "Transfer", "Mitigate", "Accept"]).fillna(0)
    fig = go.Figure(go.Bar(
        y=resp_counts.index, x=resp_counts.values, orientation="h",
        marker_color=[RED, AMBER, BLUE, EMERALD],
    ))
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=320, margin=dict(t=10, b=10, l=10, r=10), xaxis_title="Number of Risks",
    )
    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------------------------
# ROW 2: Top Priority table | Risk Matrix heatmap
# ---------------------------------------------------------------------------
col4, col5 = st.columns([1, 1.2])

with col4:
    st.subheader("Top Priority Risks")
    top = df.sort_values("risk_score", ascending=False).head(8)[["id", "description", "risk_score"]]
    st.dataframe(
        top.rename(columns={"id": "ID", "description": "Risk Description", "risk_score": "Score"}),
        width='stretch', hide_index=True,
    )

with col5:
    st.subheader("Risk Assessment Matrix")
    prob_order = ["Very High", "High", "Medium", "Low", "Very Low"]
    impact_order = ["Very Low", "Minor", "Moderate", "Major", "Critical"]
    matrix = pd.crosstab(df["prob_label"], df["impact_label"]).reindex(index=prob_order, columns=impact_order, fill_value=0)
    fig = go.Figure(data=go.Heatmap(
        z=matrix.values, x=impact_order, y=prob_order,
        colorscale=[[0, "#0d3b2e"], [0.5, AMBER], [1, RED]],
        text=matrix.values, texttemplate="%{text}", textfont={"color": "#fff", "size": 14},
        showscale=False,
    ))
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=320, margin=dict(t=10, b=10, l=10, r=10),
        xaxis_title="Impact", yaxis_title="Probability",
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Cell values = number of risks at that probability × impact combination.")

# ---------------------------------------------------------------------------
# ROW 3: Risk Owner | Impact Category
# ---------------------------------------------------------------------------
col6, col7 = st.columns(2)

with col6:
    st.subheader("Risk Owner")
    owner_counts = df["owner"].value_counts()
    fig = go.Figure(go.Bar(x=owner_counts.index, y=owner_counts.values, marker_color=BLUE))
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=280, margin=dict(t=10, b=10, l=10, r=10))
    st.plotly_chart(fig, use_container_width=True)

with col7:
    st.subheader("Impact Category")
    impact_cat_counts = df["impact_category"].value_counts()
    fig = go.Figure(go.Bar(x=impact_cat_counts.index, y=impact_cat_counts.values, marker_color=EMERALD))
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=280, margin=dict(t=10, b=10, l=10, r=10))
    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------------------------
# INSIGHT ENGINE
# ---------------------------------------------------------------------------
st.divider()
st.subheader("🧠 Insight Engine — What the Register Shows")

insights = []
critical_unmitigated = df[(df["risk_score"] >= 70) & (df["status"] != "Closed")]
if len(critical_unmitigated) > 0:
    insights.append(f"⚠️ {len(critical_unmitigated)} risk(s) score 70+ (high severity) and remain open — these warrant immediate attention: {', '.join(critical_unmitigated['id'].tolist())}.")

not_started_high = df[(df["status"] == "Not Started") & (df["risk_score"] >= 50)]
if len(not_started_high) > 0:
    insights.append(f"⚠️ {len(not_started_high)} high-scoring risk(s) haven't been started yet: {', '.join(not_started_high['id'].tolist())}.")

top_category = df.groupby("category")["risk_score"].sum().idxmax()
insights.append(f"📊 '{top_category}' is the highest cumulative-risk category — concentrate mitigation resources there first.")

accept_high = df[(df["response"] == "Accept") & (df["risk_score"] >= 50)]
if len(accept_high) > 0:
    insights.append(f"⚠️ {len(accept_high)} risk(s) scoring 50+ are marked 'Accept' — confirm this is a deliberate risk-appetite decision, not an oversight.")

closure_rate = round(closed / total_risks * 100) if total_risks else 0
insights.append(f"✅ {closure_rate}% of tracked risks are closed ({closed} of {total_risks}).")

top_owner = df["owner"].value_counts().idxmax()
insights.append(f"📋 '{top_owner}' holds the most risk items — check capacity for timely remediation.")

for ins in insights:
    st.write(ins)

# ---------------------------------------------------------------------------
# PDF EXPORT
# ---------------------------------------------------------------------------
def generate_risk_pdf(df, avg_score, active, closed, insights):
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=18*mm, bottomMargin=18*mm, leftMargin=18*mm, rightMargin=18*mm)
    styles = getSampleStyleSheet()
    navy = colors.HexColor("#0B1F3A")
    amber = colors.HexColor("#B77A00")
    title_style = ParagraphStyle("title", parent=styles["Title"], textColor=navy, fontSize=20)
    h2_style = ParagraphStyle("h2", parent=styles["Heading2"], textColor=navy, fontSize=13, spaceBefore=14)
    body_style = ParagraphStyle("body", parent=styles["BodyText"], fontSize=9.5, leading=13)
    caption = ParagraphStyle("caption", parent=styles["BodyText"], fontSize=8, textColor=colors.grey)

    elems = [
        Paragraph("NEXIQO", ParagraphStyle("brand", parent=styles["Title"], textColor=amber, fontSize=14)),
        Paragraph("Risk Intelligence Report", title_style),
        Paragraph(f"Generated {datetime.now().strftime('%d %b %Y')}", caption),
        Spacer(1, 10),
        Paragraph("Summary", h2_style),
        Paragraph(f"Total Risks: {len(df)} &nbsp;|&nbsp; Active: {active} &nbsp;|&nbsp; Closed: {closed} &nbsp;|&nbsp; Average Score: {avg_score}/100", body_style),
        Spacer(1, 10),
        Paragraph("Top Priority Risks", h2_style),
    ]
    top = df.sort_values("risk_score", ascending=False).head(8)[["id", "description", "risk_score"]]
    rows = [["ID", "Description", "Score"]] + top.values.tolist()
    t = Table(rows, hAlign="LEFT", colWidths=[18*mm, 120*mm, 20*mm])
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),navy),("TEXTCOLOR",(0,0),(-1,0),colors.white),
                           ("FONTSIZE",(0,0),(-1,-1),8.5),("GRID",(0,0),(-1,-1),0.4,colors.lightgrey),
                           ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.whitesmoke, colors.white])]))
    elems.append(t)
    elems.append(Spacer(1, 10))
    elems.append(Paragraph("Insight Engine — Key Observations", h2_style))
    for ins in insights:
        clean = ins.replace("⚠️", "").replace("✅", "").replace("📊", "").replace("📋", "").strip()
        elems.append(Paragraph(f"- {clean}", body_style))
    elems.append(Spacer(1, 16))
    elems.append(Paragraph("Generated by Nexiqo Risk Intelligence Engine. For illustrative/educational use.", caption))
    doc.build(elems)
    buf.seek(0)
    return buf

st.subheader("📄 Executive Risk Report")
pdf_buf = generate_risk_pdf(df, avg_score, active, closed, insights)
st.download_button("⬇️ Download PDF Report", data=pdf_buf, file_name="Nexiqo_Risk_Report.pdf", mime="application/pdf")
