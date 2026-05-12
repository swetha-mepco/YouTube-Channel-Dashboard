"""
Unified Dashboard Utilities - Common functions for all sections
=============================================================
Extracted from task pages: channels, metrics, charts, helpers
"""

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from database.db import get_session
from sqlalchemy import text
from data_processing.metrics_calculator import get_channel_summary
from analytics_queries import get_channel_metrics

# NOTE: analytics_queries.py in this repo does not provide get_channel_monthly_trends.
# The unified app only needs charts for Task 13; those are handled inside the menu routing
# pages or by other helper functions.
get_channel_monthly_trends = None


# ============================================================
# Channel Data Functions
# ============================================================
def get_all_channels():
    """Get all channels from database."""
    try:
        session = get_session()
        query = text("""
            SELECT channel_uid, name, subscribers, total_views, total_videos
            FROM channels ORDER BY name
        """)
        result = session.execute(query).fetchall()
        session.close()
        return pd.DataFrame(
            result,
            columns=["channel_uid", "name", "subscribers", "total_views", "total_videos"]
        )
    except:
        return pd.DataFrame()

def get_channel_dict(channels_df):
    """Create name-to-UID mapping."""
    return dict(zip(channels_df["name"], channels_df["channel_uid"]))

# ============================================================
# Metrics Display
# ============================================================
def display_metric_cards(channels_df, title="Key Metrics"):
    """Display KPI cards for channels."""
    if channels_df.empty:
        st.warning("No data available")
        return
    
    st.subheader(title)
    col1, col2, col3, col4 = st.columns(4)
    
    total_subs = channels_df["subscribers"].sum()
    total_videos = channels_df["total_videos"].sum()
    total_views = channels_df["total_views"].sum()
    num_channels = len(channels_df)
    
    with col1: st.metric("Total Subscribers", f"{total_subs:,}")
    with col2: st.metric("Total Videos", f"{total_videos:,}")
    with col3: st.metric("Total Views", f"{total_views:,}")
    with col4: st.metric("Channels", f"{num_channels}")

def display_channel_metrics(channel_uid, channel_name):
    """Display detailed metrics for single channel."""
    summary = get_channel_summary(channel_uid)
    if not summary:
        st.warning(f"No data for {channel_name}")
        return
    
    st.subheader(f"📺 {channel_name}")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Subscribers", f"{summary['total_subscribers']:,}")
    with col2:
        st.metric("Videos", f"{summary['total_videos']:,}")
    with col3:
        st.metric("Views", f"{summary['total_channel_views']:,}")
    with col4:
        st.metric("Engagement", f"{summary['engagement_rate']:.1f}%")

# ============================================================
# Channel Selection Sidebar
# ============================================================
def channel_sidebar(channels_df, section_name="Channel Selection"):
    """Common channel selection UI."""
    st.sidebar.title(f"📺 {section_name}")
    
    if channels_df.empty:
        st.sidebar.warning("⚠️ No channels found. Use 'Analyse Channels' first!")
        return None, []
    
    channel_options = ["All Channels"] + channels_df["name"].tolist()
    selected_channel = st.sidebar.selectbox("Channel", channel_options)
    
    enable_comparison = st.sidebar.checkbox("Compare Channels")
    if enable_comparison:
        selected_channels = st.sidebar.multiselect(
            "Select Channels", channels_df["name"].tolist()
        )
    else:
        selected_channels = []
    
    channel_uid = None
    if selected_channel != "All Channels":
        channel_uid = channels_df[channels_df["name"] == selected_channel]["channel_uid"].iloc[0]
    
    return channel_uid, selected_channels

# ============================================================
# Chart Functions (from task12)
# ============================================================
def views_over_time_chart(df):
    """Line chart: views over time."""
    if df.empty: return
    
    views_time = df.groupby("date")["view_count"].sum().reset_index().sort_values("date")
    fig = px.line(views_time, x="date", y="view_count", 
                  title="📈 Views Over Time", markers=True)
    fig.update_layout(template="plotly_white")
    st.plotly_chart(fig, use_container_width=True)

def top_videos_chart(df, top_n=10):
    """Bar chart: top videos."""
    if df.empty: return
    
    top_vids = df.nlargest(top_n, "view_count")[["title", "view_count", "channel_name"]]
    fig = px.bar(top_vids, x="view_count", y="title", orientation="h",
                 title=f"🎬 Top {top_n} Videos", color="view_count")
    fig.update_layout(template="plotly_white", height=400)
    st.plotly_chart(fig, use_container_width=True)

# ============================================================
# Comparison Functions (from task15)
# ============================================================
def channel_comparison_table(selected_channels, channels_df):
    """Display comparison table."""
    if not selected_channels:
        return
    
    uids = channels_df[channels_df["name"].isin(selected_channels)]["channel_uid"].tolist()
    metrics_df = get_channel_metrics(uids)
    if not metrics_df.empty:
        st.dataframe(metrics_df, use_container_width=True)

def monthly_trends_chart(selected_channels, channels_df):
    """Monthly trends line chart."""
    if not selected_channels:
        return
    
    uids = channels_df[channels_df["name"].isin(selected_channels)]["channel_uid"].tolist()
    trends_df = get_channel_monthly_trends(uids)
    if trends_df.empty: return
    
    trends_df["month"] = pd.to_datetime(trends_df["month"] + "-01")
    fig = px.line(trends_df, x="month", y="monthly_views", color="channel_uid",
                  title="📈 Monthly Views Trends")
    st.plotly_chart(fig, use_container_width=True)

# ============================================================
# Data Functions
# ============================================================
def get_channel_videos(channel_uid):
    """Get videos for channel (from task11)."""
    session = get_session()
    query = text("""
        SELECT title, view_count, like_count, comment_count, published_at
        FROM videos WHERE channel_uid = :channel_uid ORDER BY published_at DESC
    """)
    result = session.execute(query, {"channel_uid": channel_uid}).fetchall()
    session.close()
    
    df = pd.DataFrame(result, columns=["title", "view_count", "like_count", 
                                     "comment_count", "published_at"])
    if not df.empty:
        df["published_at"] = pd.to_datetime(df["published_at"])
        df["date"] = df["published_at"].dt.date
        df["engagement"] = ((df["like_count"] + df["comment_count"]) / df["view_count"] * 100).fillna(0)
    return df

