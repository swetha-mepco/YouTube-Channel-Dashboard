import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
from data_processing.youtube_api import get_channel_data

# --------------------------
# Page Configuration
# --------------------------
st.set_page_config(
    page_title="YouTube Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# --------------------------
# Sidebar (Instructions / Input)
# --------------------------
st.sidebar.title("YouTube Analytics")
st.sidebar.info(
    """
    Enter a YouTube Channel ID to fetch channel details.
    
    **Steps:**
    1. Go to YouTube and copy the channel ID.
    2. Paste it in the field below.
    3. Click 'Fetch Channel Data'.
    """
)

channel_id = st.sidebar.text_input("Enter Channel ID")

# --------------------------
# Main Page Header
# --------------------------
st.title("📊 YouTube Channel Analytics Dashboard")

# --------------------------
# Fetch Channel Data Button
# --------------------------
if st.sidebar.button("Fetch Channel Data"):
    if not channel_id:
        st.warning("Please enter a valid Channel ID.")
    else:
        with st.spinner("Fetching channel data..."):
            df = get_channel_data(channel_id)
            if df is not None:
                st.success("✅ Channel data fetched successfully!")
                
                # --------------------------
                # Display Metrics in Columns
                # --------------------------
                col1, col2, col3 = st.columns(3)
                
                col1.metric("Subscribers", f"{df['subscribers'][0]}")
                col2.metric("Total Views", f"{df['total_views'][0]}")
                col3.metric("Total Videos", f"{df['total_videos'][0]}")
                
                # --------------------------
                # Display Channel Info
                # --------------------------
                st.subheader("Channel Information")
                st.write(f"**Channel Name:** {df['channel_name'][0]}")
                st.write(f"**Description:** {df['description'][0]}")
                st.write(f"**Created At:** {df['created_at'][0]}")
            else:
                st.error("❌ Invalid Channel ID. Please try again.")
