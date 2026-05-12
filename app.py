"""
YouTube Channel Dashboard Analysis - Main App (Menus Only)
===========================================================
Left side: project title only (no buttons)
Left menu: none
Right side: project title only + menu options
Menu mapping:
- Analyse Channels -> Task 10
- Dashboard -> Task 11
- Videos -> Task 12
- Comparison + Channel Insights -> Task 13
- Reports & Exports -> Task 16
- Help & FAQ -> Task 17
"""


import streamlit as st
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), ".")))

import pandas as pd
import plotly.express as px
# Keep only shared imports here; task pages will be rendered directly
from data_processing.video_extractor import get_channel_info, get_all_video_ids, get_video_details
from data_processing.data_insertion import store_channel_data
from database.db import get_session
from sqlalchemy import text
from utils.error_handler import validate_channel_id

# Import pages only; we will render them via streamlit.
from pages import (
    app_task10,
    app_task11,
    app_task12,
    app_task13,
    app_task16,
    app_task17,
)

# If the page modules don’t expose a render() function, we fall back to running
# their module-level Streamlit code via import. This keeps the expected outputs
# identical to the original task pages.



# ============================================================
# Page Configuration + Enhanced CSS
# ============================================================
st.set_page_config(
    page_title="YouTube Channel Dashboard Analysis", 
    page_icon="📊", 
    layout="wide"
)

# Professional Dashboard CSS
st.markdown("""
<style>
    /* Header Styling */
    .main-header {font-size: 3rem; color: #1f77b4; text-align: center;}
    .section-header {font-size: 2rem; color: #ff7f0e;}
    
    /* Sidebar Enhancements */
    [data-testid="stSidebar"] {background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);}
    .sidebar-title {color: white !important; font-size: 1.5rem;}
    
    /* Cards & Metrics */
    .metric-card {background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                  color: white; padding: 1rem; border-radius: 10px; margin: 0.5rem;}
    
    /* Responsive */
    @media (max-width: 768px) {
        .main .block-container {padding: 1rem;}
        .metric-card {margin: 0.25rem;}
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# Global Data Cache
# ============================================================
from utils.dashboard_utils import get_all_channels, display_metric_cards, display_channel_metrics, channel_sidebar, \
    top_videos_chart, views_over_time_chart, channel_comparison_table, monthly_trends_chart, get_channel_videos

@st.cache_data
def load_global_data():
    channels_df = get_all_channels()
    return channels_df

channels_df = load_global_data()


# ============================================================
# Enhanced Sidebar Navigation (User Requested Menus)
# ============================================================
with st.sidebar:
    st.markdown('<h1 class="sidebar-title">📊 YouTube Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    menu_options = [
        "🏠 Home",
        "📊 Dashboard", 
        "🔍 Analyse Channels",
        "🎬 Videos",
        "⚖️ Comparison",
        "📈 Channel Insights",
        "📤 Reports & Exports",
        "❓ Help & FAQ"
    ]
    
    selected_page = st.radio("Navigate:", menu_options, index=0)


# ============================================================
# HOME - Dashboard Overview
# ============================================================
if selected_page == "🏠 Home":
    st.markdown('<h1 class="main-header">🎯 YouTube Channel Dashboard Analysis</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Welcome Section
    col1, col2 = st.columns([2,1])
    with col1:
        st.markdown("""
        ## 🚀 Complete Analytics Platform
        
        **Key Features:**
        - 📈 Real-time channel & video analytics
        - ⚖️ Multi-channel comparison
        - 📊 Interactive visualizations
        - 📤 Professional PDF/CSV/Excel exports
        - 🔍 Advanced search & filtering
        
        **Get Started:** Add channels via **Analyse Channels** 👈
        """)
    
    with col2:
        st.markdown("### 📊 Quick Stats")
        display_metric_cards(channels_df)
    
    # Recent Activity
    if not channels_df.empty:
        st.markdown("---")
        st.subheader("🕒 Recently Analyzed Channels")
        recent = channels_df.head(5)
        for _, row in recent.iterrows():
            with st.expander(f"📺 {row['name']}"):
                st.metric("Subscribers", f"{row['subscribers']:,}")
                st.metric("Videos", f"{row['total_videos']:,}")
    
    st.markdown("---")
    st.markdown("*Powered by YouTube Data API v3*")

# ============================================================
# DASHBOARD - Channel Overview (Task 11)
# ============================================================
elif selected_page == "📊 Dashboard":
    # Render the original Task 11 page exactly
    import importlib
    importlib.reload(app_task11)
    # NOTE: app_task11 already renders its own headers/content.
    st.stop()

    
    if channels_df.empty:
        st.warning("⚠️ No data. Add channels first!")
    else:
        channel_uid, selected_channels = channel_sidebar(channels_df, "Dashboard")
        
        if channel_uid:
            display_channel_metrics(channel_uid, 
                channels_df[channels_df['channel_uid']==channel_uid]['name'].iloc[0])
        else:
            display_metric_cards(channels_df, "Platform Summary")
        
        if selected_channels:
            st.subheader("🔄 Channel Comparison")
            channel_comparison_table(selected_channels, channels_df)

# ============================================================
# ANALYSE CHANNELS - Data Collection (Task 8)
# ============================================================
elif selected_page == "🔍 Analyse Channels":
    import importlib
    importlib.reload(app_task10)
    st.stop()

    
    st.info("👈 Enter Channel ID → Fetch → Store Data")
    
    col1, col2 = st.columns(2)
    with col1:
        channel_id = st.text_input("Enter YouTube Channel ID", placeholder="UC_x5XG1OV2P6uZZ5FSM9Ttw")
        if st.button("🚀 Fetch & Store Data", type="primary"):
            if validate_channel_id(channel_id):
                with st.spinner("Processing..."):
                    channel_data = get_channel_info(channel_id)
                    video_ids = get_all_video_ids(channel_id)
                    videos_list = get_video_details(video_ids)
                    
                    # Store data
                    store_channel_data(channel_data, videos_list)
                    st.success("✅ Data stored successfully!")
                    st.rerun()
            else:
                st.error("❌ Invalid Channel ID")
    
    with col2:
        st.subheader("📋 Recent Channels")
        display_metric_cards(channels_df)

# ============================================================
# VIDEOS - Video Analysis (Task 14 style)
# ============================================================
elif selected_page == "🎬 Videos":
    import importlib
    importlib.reload(app_task12)
    st.stop()

    
    channel_uid, _ = channel_sidebar(channels_df, "Video Analysis")
    
    if channel_uid and not channels_df.empty:
        videos_df = get_channel_videos(channel_uid)
        if not videos_df.empty:
            st.subheader("📈 Video Performance")
            top_videos_chart(videos_df)
            views_over_time_chart(videos_df)
        else:
            st.info("No videos found for this channel")
    else:
        st.info("Select a channel to analyze videos")

# ============================================================
# COMPARISON - Channel Comparison (Task 15)
# ============================================================
elif selected_page == "⚖️ Comparison":
    import importlib
    importlib.reload(app_task13)
    st.stop()

    
    _, selected_channels = channel_sidebar(channels_df, "Comparison")
    
    if selected_channels:
        st.subheader("📊 Metrics Comparison")
        channel_comparison_table(selected_channels, channels_df)
        st.subheader("📈 Monthly Trends")
        monthly_trends_chart(selected_channels, channels_df)
    else:
        st.info("👈 Select 2+ channels to compare")

# ============================================================
# CHANNEL INSIGHTS - Advanced Analytics (Task 13/12)
# ============================================================
elif selected_page == "📈 Channel Insights":
    import importlib
    importlib.reload(app_task13)
    st.stop()

    
    channel_uid, _ = channel_sidebar(channels_df, "Insights")
    
    if channel_uid:
        videos_df = get_channel_videos(channel_uid)
        if not videos_df.empty:
            st.subheader("🔥 Top Videos")
            top_videos_chart(videos_df)
            st.subheader("📊 Trends")
            views_over_time_chart(videos_df)
    else:
        st.info("Select a channel")

# ============================================================
# SEARCH & FILTER - Advanced Search (Task 14/16)
# ============================================================
elif selected_page == "🔎 Search & Filter":
    st.markdown('<h1 class="section-header">🔎 Search & Filter Dashboard</h1>', unsafe_allow_html=True)
    
    search_query = st.text_input("Search videos/channels...")
    min_views = st.slider("Min Views", 0, 1000000, 10000)
    
    session = get_session()
    query = text("""
        SELECT v.title, v.view_count, v.like_count, c.name
        FROM videos v JOIN channels c ON v.channel_uid = c.channel_uid
        WHERE v.view_count >= :min_views
    """)
    result = session.execute(query, {"min_views": min_views}).fetchall()
    session.close()
    
    filtered_df = pd.DataFrame(result, columns=["title", "views", "likes", "channel"])
    if not search_query:
        st.dataframe(filtered_df)
    else:
        st.dataframe(filtered_df[filtered_df["title"].str.contains(search_query, case=False)])

# ============================================================
# REPORTS & EXPORTS (Task 16 simplified)
# ============================================================
elif selected_page == "📤 Reports & Exports":
    import importlib
    importlib.reload(app_task16)
    st.stop()

    
    st.info("📊 Download platform data")
    
    if not channels_df.empty:
        csv = channels_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            "📄 Download Channels CSV", 
            csv, "youtube_channels.csv", "text/csv"
        )
        
        # Sample metrics
        metrics_df = get_all_channels()
        excel_data = metrics_df.to_excel(index=False)
        st.download_button(
            "📊 Download Excel", 
            excel_data, "youtube_dashboard.xlsx", "application/vnd.ms-excel"
        )
    else:
        st.warning("Add data first!")

# ============================================================
# HELP & FAQ (Task 18)
# ============================================================
elif selected_page == "❓ Help & FAQ":
    import importlib
    importlib.reload(app_task17)
    st.stop()

    
    st.markdown("""
    ## 🎯 Quick Start
    1. **Analyse Channels** → Add YouTube channels
    2. **Dashboard** → View metrics  
    3. **Videos** → Analyze performance
    4. **Comparison** → Multi-channel analysis
    5. **Export** → Download reports
    
    ## 📊 Metrics Explained
    - **Engagement Rate**: (Likes + Comments) / Views × 100
    - **Subscriber Ratio**: Views per subscriber
    
    ## 🔧 Troubleshooting
    - No data? Run **Analyse Channels**
    - API quota? Wait or use different channel IDs
    
    ## 📈 Features
    - Responsive design ✓
    - Real-time charts ✓  
    - PDF/CSV exports ✓
    - Multi-channel comparison ✓
    """)

# ============================================================
# Footer
# ============================================================
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 2rem;'>
    <h3>✅ Complete YouTube Analytics Dashboard</h3>
    <p>All features integrated | Single file | Professional UI | Export ready</p>
    <small>👈 Use sidebar navigation | Data stored in youtube_analytics.db</small>
</div>
""", unsafe_allow_html=True)

