import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from data.loader import load_tsa_data, get_summary_metrics
import io

st.set_page_config(
    page_title="TSA Operations KPI Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Styles ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .kpi-card {
        background: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 8px;
        padding: 16px 20px;
        margin-bottom: 8px;
    }
    .kpi-label { font-size: 13px; color: #6c757d; margin: 0; font-weight: 500; }
    .kpi-value { font-size: 28px; font-weight: 700; color: #212529; margin: 4px 0 2px; }
    .kpi-delta-pos { font-size: 13px; color: #198754; font-weight: 500; }
    .kpi-delta-neg { font-size: 13px; color: #dc3545; font-weight: 500; }
    .section-header {
        font-size: 15px; font-weight: 600; color: #343a40;
        border-bottom: 2px solid #212529;
        padding-bottom: 6px; margin: 24px 0 16px;
    }
    .stSelectbox label, .stMultiSelect label { font-weight: 500; font-size: 13px; }
</style>
""", unsafe_allow_html=True)


# ── Sidebar Filters ──────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### Filters")
    st.markdown("---")

    df_raw = load_tsa_data()

    years = sorted(df_raw["year"].unique(), reverse=True)
    selected_years = st.multiselect("Fiscal Year", years, default=years[:2])

    regions = ["All Regions"] + sorted(df_raw["region"].unique().tolist())
    selected_region = st.selectbox("Region", regions)

    checkpoints = ["All Checkpoints"] + sorted(df_raw["checkpoint"].unique().tolist())
    selected_checkpoint = st.selectbox("Checkpoint / Airport", checkpoints)

    agg_level = st.radio("Aggregation", ["Monthly", "Quarterly"], horizontal=True)

    st.markdown("---")
    st.markdown("**Reporting Period**")
    st.caption(f"Data through: {df_raw['date'].max().strftime('%B %Y')}")


# ── Filter data ──────────────────────────────────────────────────────────────
df = df_raw.copy()
if selected_years:
    df = df[df["year"].isin(selected_years)]
if selected_region != "All Regions":
    df = df[df["region"] == selected_region]
if selected_checkpoint != "All Checkpoints":
    df = df[df["checkpoint"] == selected_checkpoint]

if df.empty:
    st.warning("No data matches your current filters. Please adjust the selection.")
    st.stop()


# ── Header ───────────────────────────────────────────────────────────────────
st.markdown("## TSA Checkpoint Operations — KPI Dashboard")
st.caption("Government Operations Analytics | Source: TSA Checkpoint Travel Numbers (data.gov)")
st.markdown("---")


# ── KPI Cards ────────────────────────────────────────────────────────────────
metrics = get_summary_metrics(df, df_raw)

col1, col2, col3, col4, col5 = st.columns(5)

def kpi_card(container, label, value, delta=None, positive_direction="up"):
    delta_html = ""
    if delta is not None:
        is_positive = (delta > 0 and positive_direction == "up") or \
                      (delta < 0 and positive_direction == "down")
        cls = "kpi-delta-pos" if is_positive else "kpi-delta-neg"
        arrow = "▲" if delta > 0 else "▼"
        delta_html = f'<p class="{cls}">{arrow} {abs(delta):.1f}% vs prior period</p>'
    container.markdown(f"""
    <div class="kpi-card">
        <p class="kpi-label">{label}</p>
        <p class="kpi-value">{value}</p>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)

kpi_card(col1, "Total Passengers Screened", metrics["total_passengers"],
         metrics.get("passengers_delta"))
kpi_card(col2, "Avg Daily Throughput", metrics["avg_daily"],
         metrics.get("daily_delta"))
kpi_card(col3, "Avg Wait Time (min)", metrics["avg_wait"],
         metrics.get("wait_delta"), positive_direction="down")
kpi_card(col4, "TSA PreCheck Utilization", metrics["precheck_pct"],
         metrics.get("precheck_delta"))
kpi_card(col5, "Compliance Rate", metrics["compliance_rate"],
         metrics.get("compliance_delta"))


# ── Throughput Trend ──────────────────────────────────────────────────────────
st.markdown('<p class="section-header">Passenger Throughput Trend</p>', unsafe_allow_html=True)

if agg_level == "Monthly":
    trend_df = df.groupby(["year_month", "year"]).agg(
        passengers=("passengers", "sum"),
        avg_wait=("avg_wait_min", "mean")
    ).reset_index().sort_values("year_month")
    x_col = "year_month"
    x_label = "Month"
else:
    trend_df = df.groupby(["quarter_label", "year"]).agg(
        passengers=("passengers", "sum"),
        avg_wait=("avg_wait_min", "mean")
    ).reset_index().sort_values("quarter_label")
    x_col = "quarter_label"
    x_label = "Quarter"

fig_trend = make_subplots(specs=[[{"secondary_y": True}]])

colors = ["#212529", "#495057", "#adb5bd"]
for i, yr in enumerate(sorted(trend_df["year"].unique())):
    yr_df = trend_df[trend_df["year"] == yr]
    fig_trend.add_trace(
        go.Bar(x=yr_df[x_col], y=yr_df["passengers"], name=str(yr),
               marker_color=colors[i % len(colors)], opacity=0.85),
        secondary_y=False
    )

fig_trend.add_trace(
    go.Scatter(x=trend_df.groupby(x_col)["avg_wait"].mean().index,
               y=trend_df.groupby(x_col)["avg_wait"].mean().values,
               name="Avg Wait (min)", mode="lines+markers",
               line=dict(color="#dc3545", width=2),
               marker=dict(size=5)),
    secondary_y=True
)

fig_trend.update_layout(
    height=340, barmode="group",
    plot_bgcolor="white", paper_bgcolor="white",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    margin=dict(l=0, r=0, t=30, b=0),
    xaxis=dict(showgrid=False, title=x_label),
    font=dict(family="Arial", size=12, color="#343a40")
)
fig_trend.update_yaxes(title_text="Passengers Screened", secondary_y=False,
                        gridcolor="#f0f0f0", tickformat=",")
fig_trend.update_yaxes(title_text="Avg Wait Time (min)", secondary_y=True,
                        showgrid=False)

st.plotly_chart(fig_trend, use_container_width=True)


# ── Row 2: Checkpoint Breakdown + Wait Time Distribution ─────────────────────
col_a, col_b = st.columns([3, 2])

with col_a:
    st.markdown('<p class="section-header">Throughput by Checkpoint</p>', unsafe_allow_html=True)
    cp_df = df.groupby("checkpoint").agg(
        passengers=("passengers", "sum"),
        avg_wait=("avg_wait_min", "mean"),
        compliance=("compliance_rate", "mean")
    ).reset_index().sort_values("passengers", ascending=True).tail(15)

    fig_bar = go.Figure(go.Bar(
        x=cp_df["passengers"], y=cp_df["checkpoint"],
        orientation="h",
        marker_color="#212529",
        text=cp_df["passengers"].apply(lambda x: f"{x/1e6:.1f}M"),
        textposition="outside"
    ))
    fig_bar.update_layout(
        height=360, plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(l=0, r=60, t=10, b=0),
        xaxis=dict(showgrid=False, visible=False),
        yaxis=dict(showgrid=False),
        font=dict(family="Arial", size=11, color="#343a40")
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col_b:
    st.markdown('<p class="section-header">Wait Time Distribution</p>', unsafe_allow_html=True)
    wait_df = df.groupby("checkpoint")["avg_wait_min"].mean().reset_index()
    bins = [0, 10, 20, 30, 45, 60, 999]
    labels = ["<10 min", "10-20 min", "20-30 min", "30-45 min", "45-60 min", ">60 min"]
    wait_df["bucket"] = pd.cut(wait_df["avg_wait_min"], bins=bins, labels=labels)
    dist_df = wait_df["bucket"].value_counts().reindex(labels).fillna(0).reset_index()
    dist_df.columns = ["bucket", "count"]

    fig_pie = go.Figure(go.Pie(
        labels=dist_df["bucket"], values=dist_df["count"],
        hole=0.45,
        marker_colors=["#212529", "#495057", "#6c757d", "#adb5bd", "#ced4da", "#dee2e6"],
        textinfo="label+percent",
        textfont_size=11
    ))
    fig_pie.update_layout(
        height=360, paper_bgcolor="white",
        margin=dict(l=0, r=0, t=10, b=0),
        showlegend=False,
        font=dict(family="Arial", size=11, color="#343a40")
    )
    st.plotly_chart(fig_pie, use_container_width=True)


# ── Row 3: Regional Performance Table ────────────────────────────────────────
st.markdown('<p class="section-header">Regional Performance Summary</p>', unsafe_allow_html=True)

region_df = df.groupby("region").agg(
    total_passengers=("passengers", "sum"),
    avg_daily_throughput=("passengers", "mean"),
    avg_wait_min=("avg_wait_min", "mean"),
    precheck_pct=("precheck_pct", "mean"),
    compliance_rate=("compliance_rate", "mean"),
    checkpoints=("checkpoint", "nunique")
).reset_index().sort_values("total_passengers", ascending=False)

region_df["total_passengers_fmt"] = region_df["total_passengers"].apply(lambda x: f"{x/1e6:.2f}M")
region_df["avg_daily_fmt"]        = region_df["avg_daily_throughput"].apply(lambda x: f"{x:,.0f}")
region_df["avg_wait_fmt"]         = region_df["avg_wait_min"].apply(lambda x: f"{x:.1f} min")
region_df["precheck_fmt"]         = region_df["precheck_pct"].apply(lambda x: f"{x:.1f}%")
region_df["compliance_fmt"]       = region_df["compliance_rate"].apply(lambda x: f"{x:.1f}%")

display_df = region_df[[
    "region", "checkpoints", "total_passengers_fmt",
    "avg_daily_fmt", "avg_wait_fmt", "precheck_fmt", "compliance_fmt"
]].rename(columns={
    "region": "Region",
    "checkpoints": "Checkpoints",
    "total_passengers_fmt": "Total Passengers",
    "avg_daily_fmt": "Avg Daily Throughput",
    "avg_wait_fmt": "Avg Wait Time",
    "precheck_fmt": "PreCheck Utilization",
    "compliance_fmt": "Compliance Rate"
})

st.dataframe(display_df, use_container_width=True, hide_index=True,
             column_config={
                 "Region": st.column_config.TextColumn(width="medium"),
                 "Total Passengers": st.column_config.TextColumn(width="medium"),
             })


# ── Export ────────────────────────────────────────────────────────────────────
st.markdown("---")
col_exp1, col_exp2, _ = st.columns([1, 1, 4])

with col_exp1:
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Export Raw Data (CSV)", csv,
                       file_name="tsa_checkpoint_data.csv", mime="text/csv")

with col_exp2:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Raw Data", index=False)
        region_df.to_excel(writer, sheet_name="Regional Summary", index=False)
    st.download_button("Export Report (Excel)", buffer.getvalue(),
                       file_name="tsa_kpi_report.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

st.caption("Dashboard built by Manasa P | Government Operations Analytics | "
           "Data: TSA Checkpoint Travel Numbers — data.gov")
