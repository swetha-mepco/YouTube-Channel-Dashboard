import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
from data_processing.youtube_api import get_multiple_channels_data

# --------------------------
# Page Configuration
# --------------------------
st.set_page_config(
    page_title="YouTube Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# --------------------------
# Sidebar - Instructions / Input
# --------------------------
st.sidebar.title("YouTube Analytics")
st.sidebar.info(
    """
Enter one or more YouTube Channel IDs (comma-separated) to fetch data.

**Example:**  
UC_x5XG1OV2P6uZZ5FSM9Ttw, UC29ju8bIPH5as8OGnQzwJyA
"""
)

channel_ids_input = st.sidebar.text_area("Channel IDs")

# --------------------------
# Main Page Header
# --------------------------
st.title("📊 YouTube Channel Analytics Dashboard")
st.markdown("""
Fetch key metrics for multiple YouTube channels in one go and view the results in an organized dashboard.
""")

# --------------------------
# Fetch Data Button
# --------------------------
if st.sidebar.button("Fetch Data"):
    if channel_ids_input.strip() == "":
        st.warning("Please enter at least one Channel ID.")
    else:
        channel_ids = [cid.strip() for cid in channel_ids_input.split(",")]
        with st.spinner("Fetching channel data..."):
            df = get_multiple_channels_data(channel_ids)
            if not df.empty:
                st.success("✅ Data fetched successfully!")

                # --------------------------
                # Display Raw Data Table
                # --------------------------
                st.subheader("Channel Data Table")
                st.dataframe(df)

                # --------------------------
                # Display Metrics in Cards
                # --------------------------
                st.subheader("Key Metrics per Channel")
                for index, row in df.iterrows():
                    st.markdown(f"### {row['channel_name']}")
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Subscribers", row['subscribers'])
                    col2.metric("Total Views", row['total_views'])
                    col3.metric("Total Videos", row['total_videos'])
                    st.markdown("---")

            else:
                st.error("❌ No valid channel data found.")
