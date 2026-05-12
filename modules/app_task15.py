"""
Task 15: Comparative Analytics Module
========================================
Channel comparison dashboard, trend charts, benchmarks, leaderboards, CSV/PDF exports.
"""

import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
import plotly.express as px
from fpdf import FPDF
from database.db import get_session
from sqlalchemy import text
from analytics_queries import (
    get_channel_metrics,
    get_channel_monthly_trends,
    get_channel_benchmarks,
    get_leaderboard,
)


def get_all_channels():
    """Get all channels."""
    session = get_session()
    query = text("SELECT channel_uid, name FROM channels ORDER BY name")
    result = session.execute(query).fetchall()
    session.close()
    return pd.DataFrame(result, columns=["channel_uid", "name"])


# ============================================================
# Page Configuration
# ============================================================
st.set_page_config(
    page_title="YouTube Dashboard - Task 15: Comparisons", page_icon="⚖️", layout="wide"
)


@st.cache_data
def get_all_channels_cached():
    """Get all channels."""
    return get_all_channels()


# ============================================================
# Helper Functions
# ============================================================
def format_number(num):
    """Format large numbers K/M."""
    if num is None or pd.isna(num):
        return "0"
    num = float(num)
    if num >= 1_000_000:
        return f"{num/1_000_000:.1f}M"
    elif num >= 1_000:
        return f"{num/1_000:.0f}K"
    return f"{num:,.0f}"


def generate_pdf(
    channels_df, trends_df, benchmarks_df, leaderboard_df, selected_channels
):
    """Generate PDF report."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 24)
    pdf.cell(0, 10, txt="YouTube Comparative Analytics Report", ln=1, align="C")
    pdf.ln(5)

    pdf.set_font("Arial", "", 14)
    pdf.cell(
        0,
        8,
        txt=f"Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}",
        ln=1,
        align="C",
    )
    pdf.cell(0, 8, txt=f"Channels: {', '.join(selected_channels)}", ln=1, align="C")
    pdf.ln(10)

    # 1. Channel Comparison Table (Full data)
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, txt="1. Channel Metrics Comparison", ln=1)
    pdf.set_font("Arial", "", 12)
    pdf.ln(5)

    # Headers
    headers = ["Channel", "Subscribers", "Total Views", "Videos", "Engagement %"]
    col_widths = [60, 35, 35, 25, 35]
    for i, header in enumerate(headers):
        pdf.cell(col_widths[i], 8, header, border=1)
    pdf.ln()

    # Data rows (all channels)
    for idx, row in channels_df.iterrows():
        pdf.cell(col_widths[0], 8, str(row["name"])[:25], border=1)
        pdf.cell(col_widths[1], 8, format_number(row["subscribers"]), border=1)
        pdf.cell(col_widths[2], 8, format_number(row["total_video_views"]), border=1)
        pdf.cell(col_widths[3], 8, str(int(row["total_videos"])), border=1)
        pdf.cell(col_widths[4], 8, f"{row['avg_engagement_rate']:.2f}%", border=1)
        pdf.ln()
    pdf.ln(10)

    # 2. Benchmarks Summary
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, txt="2. Performance vs Database Averages", ln=1)
    pdf.set_font("Arial", "", 12)
    pdf.ln(5)

    benchmark_cols = [
        "avg_subscribers",
        "avg_total_video_views",
        "avg_total_videos",
        "avg_engagement_rate",
    ]
    metric_cols = [
        "subscribers",
        "total_video_views",
        "total_videos",
        "avg_engagement_rate",
    ]
    metric_names = ["Subscribers", "Total Views", "Videos", "Engagement Rate"]
    for i, b_col in enumerate(benchmark_cols):
        avg_val = float(benchmarks[b_col].iloc[0])
        ch_avg = float(channels_df[metric_cols[i]].mean())
        delta_pct = ((ch_avg - avg_val) / avg_val * 100) if avg_val > 0 else 0
        delta_str = f" (+{delta_pct:.1f}%)" if delta_pct > 0 else f" ({delta_pct:.1f}%)"
        pdf.cell(
            0,
            6,
            f"{metric_names[i]}: {format_number(ch_avg)} (vs avg {format_number(avg_val)}){delta_str}",
            ln=1,
        )
    pdf.ln(10)

    # 3. Top Leaderboard
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, txt="3. Overall Leaderboard (Top 10)", ln=1)
    pdf.set_font("Arial", "", 11)
    pdf.ln(5)

    headers = ["Rank", "Channel", "Subscribers", "Total Views"]
    col_widths = [20, 60, 50, 60]
    for i, header in enumerate(headers):
        pdf.cell(col_widths[i], 8, header, border=1)
    pdf.ln()

    for idx, row in leaderboard_df.head(5).iterrows():
        pdf.cell(col_widths[0], 8, str(idx + 1), border=1)
        pdf.cell(col_widths[1], 8, str(row["name"])[:25], border=1)
        pdf.cell(col_widths[2], 8, format_number(row["subscribers"]), border=1)
        pdf.cell(col_widths[3], 8, format_number(row["total_video_views"]), border=1)
        pdf.ln()

    pdf.ln(5)
    pdf.set_font("Arial", "I", 10)
    pdf.cell(
        0,
        5,
        "Note: Generated from YouTube Analytics Dashboard | Data as of report time",
        ln=1,
        align="C",
    )

    filename = f"youtube_comparison_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.pdf"
    pdf.output(filename)
    return filename


# ============================================================
# Sidebar
# ============================================================
st.sidebar.title("⚖️ Task 15: Comparative Analytics")
st.sidebar.markdown("---")

channels_df = get_all_channels_cached()
if channels_df.empty:
    st.sidebar.warning("No channels found. Run Task 8 to fetch data.")
    st.stop()

channel_names = channels_df["name"].tolist()
selected_channels = st.sidebar.multiselect(
    "Select 2-3 Channels for Comparison",
    channel_names,
    max_selections=3,
    key="selected_channels",
)

if len(selected_channels) < 2:
    st.sidebar.info("Please select at least 2 channels.")
    st.stop()

channel_uids = channels_df[channels_df["name"].isin(selected_channels)][
    "channel_uid"
].tolist()

leaderboard_metric = st.sidebar.radio(
    "Leaderboard by:",
    options=["subscribers", "total_video_views", "avg_engagement_rate", "total_videos"],
    key="leader_metric",
)

# ============================================================
# Main Content
# ============================================================
st.title("⚖️ Task 15: Channel Comparison Dashboard")
st.markdown("---")

# 1. Comparison Table
st.subheader("📊 1. Channel Comparison Metrics")
metrics_df = get_channel_metrics(channel_uids)
if not metrics_df.empty:
    metrics_df["name"] = metrics_df["name"].str[:30]  # truncate
    metrics_df_display = metrics_df[
        [
            "name",
            "subscribers",
            "total_video_views",
            "total_videos",
            "avg_engagement_rate",
        ]
    ].copy()
    metrics_df_display["subscribers"] = metrics_df_display["subscribers"].apply(
        format_number
    )
    metrics_df_display["total_video_views"] = metrics_df_display[
        "total_video_views"
    ].apply(format_number)
    metrics_df_display["avg_engagement_rate"] = (
        pd.to_numeric(metrics_df_display["avg_engagement_rate"], errors="coerce")
        .fillna(0)
        .round(2)
        .astype(str)
        + "%"
    )
    st.dataframe(metrics_df_display, use_container_width=True)

    # 2. Trend Charts
    st.subheader("📈 2. Trend Comparison (Monthly Views)")
    trends_df = get_channel_monthly_trends(channel_uids)
    if not trends_df.empty:
        trends_df["month"] = pd.to_datetime(trends_df["month"] + "-01")
        trends_melt = (
            pd.pivot(
                trends_df, index="month", columns="channel_uid", values="monthly_views"
            )
            .reset_index()
            .melt(id_vars="month")
        )
        trends_melt["channel_name"] = trends_melt["channel_uid"].map(
            dict(zip(channel_uids, selected_channels))
        )
        fig_trend = px.line(
            trends_melt,
            x="month",
            y="value",
            color="channel_name",
            title="Monthly Views Over Time",
        )
        fig_trend.update_layout(xaxis_title="Month", yaxis_title="Views")
        st.plotly_chart(fig_trend, use_container_width=True)

    # 3. Benchmarks
    st.subheader("📊 3. Benchmark Analysis (vs Database Average)")
    benchmarks = get_channel_benchmarks()
    if not benchmarks.empty and not metrics_df.empty:
        col1, col2, col3, col4 = st.columns(4)
        benchmark_cols = [
            "avg_subscribers",
            "avg_total_video_views",
            "avg_total_videos",
            "avg_engagement_rate",
        ]
        metric_cols = [
            "subscribers",
            "total_video_views",
            "total_videos",
            "avg_engagement_rate",
        ]
        metric_labels = [
            "Avg Subscribers",
            "Avg Total Video Views",
            "Avg Total Videos",
            "Avg Engagement Rate",
        ]
        for i, b_col in enumerate(benchmark_cols):
            avg_val = float(benchmarks[b_col].iloc[0])
            ch_val = float(metrics_df[metric_cols[i]].mean())
            delta = ch_val - avg_val
            delta_pct = (delta / avg_val * 100) if avg_val > 0 else 0
            is_number = (
                "views" in metric_labels[i].lower()
                or "subscribers" in metric_labels[i].lower()
            )
            with [col1, col2, col3, col4][i]:
                st.metric(
                    label=metric_labels[i],
                    value=format_number(ch_val) if is_number else f"{ch_val:.2f}%",
                    delta=f"{delta_pct:+.1f}%",
                )

    # 4. Leaderboard
    st.subheader("🏆 4. Leaderboard")
    leaderboard = get_leaderboard(leaderboard_metric)
    if not leaderboard.empty:
        leaderboard["rank"] = range(1, len(leaderboard) + 1)
        st.dataframe(
            leaderboard.style.format(
                {"subscribers": format_number, "total_video_views": format_number}
            ),
            use_container_width=True,
        )

    # 5. Exports
    st.subheader("📥 5. Export Report")
    col_csv, col_pdf = st.columns(2)
    with col_csv:
        csv = metrics_df.to_csv(index=False).encode("utf-8")
        st.download_button("💾 Download CSV", csv, "channel_comparison.csv", "text/csv")
    with col_pdf:
        if st.button("📄 Generate PDF Report"):
            filename = generate_pdf(
                metrics_df, trends_df, benchmarks, leaderboard, selected_channels
            )
            with open(filename, "rb") as f:
                st.download_button(
                    "📥 Download PDF",
                    f.read(),
                    "channel_comparison.pdf",
                    "application/pdf",
                )

else:
    st.info("No data for selected channels.")

st.markdown("---")
st.markdown(
    """
<div style='text-align: center; color: gray;'>
    <p>✅ Task 15 Complete | Multi-Channel Comparison | Trends | Benchmarks | Leaderboard | Exports</p>
</div>
""",
    unsafe_allow_html=True,
)
