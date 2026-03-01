"""
Task 11: Interactive Dashboard - Channel Overview Page
=====================================================
This module creates the main dashboard page displaying:
- Sidebar navigation with channel selection
- Key metrics with delta indicators
- Channel comparison feature
- Date range filters
"""

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
from database.db import get_session
from sqlalchemy import text
from data_processing.metrics_calculator import get_channel_summary, get_channel_metrics


# ============================================================
# Page Configuration
# ============================================================
st.set_page_config(
    page_title="YouTube Dashboard - Channel Overview",
    page_icon="📊",
    layout="wide"
)


# ============================================================
# Helper Functions
# ============================================================
def get_all_channels():
    """Get all channels from database."""
    session = get_session()
    query = text("""
        SELECT channel_uid, name, subscribers, total_views, total_videos
        FROM channels
        ORDER BY name
    """)
    result = session.execute(query).fetchall()
    session.close()
    
    return pd.DataFrame(result, columns=["channel_uid", "name", "subscribers", "total_views", "total_videos"])


def get_channel_data(channel_uid):
    """Get detailed channel data."""
    session = get_session()
    query = text("""
        SELECT 
            v.title,
            v.view_count,
            v.like_count,
            v.comment_count,
            v.published_at,
            v.duration
        FROM videos v
        WHERE v.channel_uid = :channel_uid
        ORDER BY v.published_at DESC
    """)
    result = session.execute(query, {"channel_uid": channel_uid}).fetchall()
    session.close()
    
    return pd.DataFrame(result, columns=["title", "view_count", "like_count", "comment_count", "published_at", "duration"])


# ============================================================
# 1️⃣ Sidebar - Channel Selection
# ============================================================
st.sidebar.title("📺 Channel Selection")

# Get all channels
channels_df = get_all_channels()

if channels_df.empty:
    st.sidebar.warning("⚠️ No channels found in database.")
    st.error("❌ Please add channels first using Task 8!")
    st.stop()

# Create channel list for dropdown
channel_list = channels_df["name"].tolist()
channel_dict = dict(zip(channels_df["name"], channels_df["channel_uid"]))

# Single Channel Selection
selected_channel = st.sidebar.selectbox(
    "Select Channel",
    ["All Channels"] + channel_list
)

# ============================================================
# 2️⃣ Date Range Filter
# ============================================================
st.sidebar.divider()
st.sidebar.title("📅 Date Range Filter")

# Date range options
date_options = ["All Time", "Last 7 Days", "Last 30 Days", "Last 90 Days", "Custom"]
selected_date_range = st.sidebar.selectbox("Select Time Period", date_options)

# Custom date range
if selected_date_range == "Custom":
    start_date = st.sidebar.date_input("Start Date")
    end_date = st.sidebar.date_input("End Date")


# ============================================================
# 3️⃣ Channel Comparison Feature
# ============================================================
st.sidebar.divider()
st.sidebar.title("🔄 Channel Comparison")

enable_comparison = st.sidebar.checkbox("Enable Channel Comparison")

if enable_comparison:
    selected_channels = st.sidebar.multiselect(
        "Select Channels to Compare",
        channel_list,
        default=[]
    )
else:
    selected_channels = []


# ============================================================
# Main Content Area
# ============================================================
st.title("📊 YouTube Channel Overview Dashboard")
st.markdown("---")


# ============================================================
# 4️⃣ Metric Cards Display
# ============================================================
def display_metric_cards(channel_name, summary):
    """Display metric cards with delta indicators."""
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="👥 Subscribers",
            value=f"{summary['total_subscribers']:,}",
            delta=None
        )
    
    with col2:
        st.metric(
            label="🎬 Total Videos",
            value=f"{summary['total_videos']:,}",
            delta=None
        )
    
    with col3:
        st.metric(
            label="👁 Total Views",
            value=f"{summary['total_channel_views']:,}",
            delta=None
        )
    
    with col4:
        st.metric(
            label="💬 Engagement Rate",
            value=f"{summary['engagement_rate']:.2f}%",
            delta=None
        )


# ============================================================
# Single Channel View
# ============================================================
if selected_channel != "All Channels":
    channel_uid = channel_dict[selected_channel]
    
    # Get channel summary
    summary = get_channel_summary(channel_uid)
    
    if summary:
        # Display channel name
        st.subheader(f"📺 {summary['channel_name']}")
        
        # Display metric cards
        display_metric_cards(selected_channel, summary)
        
        # Additional metrics
        st.markdown("---")
        st.subheader("📈 Additional Metrics")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.info(f"**Avg Views per Video:** {summary['avg_views_per_video']:,.0f}")
        
        with col2:
            st.info(f"**Avg Likes per Video:** {summary['avg_likes_per_video']:,.0f}")
        
        with col3:
            st.info(f"**Avg Comments per Video:** {summary['avg_comments_per_video']:,.0f}")
        
        col4, col5 = st.columns(2)
        
        with col4:
            st.success(f"**Subscriber to View Ratio:** {summary['subscriber_to_view_ratio']:.2f}")
        
        with col5:
            st.warning(f"**Total Likes:** {summary['avg_likes_per_video'] * summary['total_videos']:,.0f}")
        
        # Get channel videos
        videos_df = get_channel_data(channel_uid)
        
        if not videos_df.empty:
            # Apply date filter
            if selected_date_range != "All Times":
                videos_df['published_at'] = pd.to_datetime(videos_df['published_at'])
                
                if selected_date_range == "Last 7 Days":
                    cutoff_date = pd.Timestamp.now() - pd.Timedelta(days=7)
                elif selected_date_range == "Last 30 Days":
                    cutoff_date = pd.Timestamp.now() - pd.Timedelta(days=30)
                elif selected_date_range == "Last 90 Days":
                    cutoff_date = pd.Timestamp.now() - pd.Timedelta(days=90)
                elif selected_date_range == "Custom":
                    cutoff_date = pd.to_datetime(start_date)
                    end_date_ts = pd.to_datetime(end_date)
                    videos_df = videos_df[(videos_df['published_at'] >= cutoff_date) & 
                                         (videos_df['published_at'] <= end_date_ts)]
                else:
                    cutoff_date = pd.Timestamp.now() - pd.Timedelta(days=365)
                
                if selected_date_range != "Custom":
                    videos_df = videos_df[videos_df['published_at'] >= cutoff_date]
            
            # Display recent videos
            st.markdown("---")
            st.subheader("🎬 Recent Videos")
            
            for idx, row in videos_df.head(10).iterrows():
                with st.expander(f"📌 {row['title']}"):
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Views", f"{row['view_count']:,}")
                    col2.metric("Likes", f"{row['like_count']:,}")
                    col3.metric("Comments", f"{row['comment_count']:,}")
                    st.write(f"**Published:** {row['published_at']}")


# ============================================================
# All Channels View
# ============================================================
elif selected_channel == "All Channels":
    st.subheader("📊 All Channels Overview")
    
    # Display all channels in a table
    st.dataframe(channels_df, use_container_width=True)
    
    # Summary statistics
    st.markdown("---")
    st.subheader("📈 Platform Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_subs = channels_df['subscribers'].sum()
    total_videos = channels_df['total_videos'].sum()
    total_views = channels_df['total_views'].sum()
    avg_engagement = 0  # Would need more complex query
    
    col1.metric("Total Subscribers", f"{total_subs:,}")
    col2.metric("Total Videos", f"{total_videos:,}")
    col3.metric("Total Views", f"{total_views:,}")
    col4.metric("Channels", f"{len(channels_df)}")


# ============================================================
# Channel Comparison View
# ============================================================
if enable_comparison and selected_channels:
    st.markdown("---")
    st.subheader("🔄 Channel Comparison")
    
    comparison_data = []
    
    for channel_name in selected_channels:
        channel_uid = channel_dict[channel_name]
        summary = get_channel_summary(channel_uid)
        
        if summary:
            comparison_data.append({
                "Channel": channel_name,
                "Subscribers": summary['total_subscribers'],
                "Videos": summary['total_videos'],
                "Views": summary['total_channel_views'],
                "Engagement Rate": f"{summary['engagement_rate']:.2f}%",
                "Avg Views/Video": f"{summary['avg_views_per_video']:,.0f}"
            })
    
    if comparison_data:
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, use_container_width=True)
        
        # Visual comparison
        st.subheader("📊 Visual Comparison")
        
        # Bar chart for subscribers
        chart_data = pd.DataFrame(comparison_data)
        st.bar_chart(chart_data.set_index("Channel")["Subscribers"])
        
        st.bar_chart(chart_data.set_index("Channel")["Videos"])


# ============================================================
# Footer
# ============================================================
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        <p>📊 YouTube Analytics Dashboard | Task 11 - Channel Overview</p>
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# Run the app
# ============================================================
if __name__ == "__main__":
    # This will run when executed directly
    print("📊 Task 11 - Channel Overview Dashboard")
    print("Run with: streamlit run app/app_task11.py")
