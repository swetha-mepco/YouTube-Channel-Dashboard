import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import re
from data_processing.youtube_api import extract_channel_data

# -----------------------------------
# 1️⃣ Page Configuration
# -----------------------------------
st.set_page_config(page_title="YouTube Analytics Dashboard", layout="wide")

# -----------------------------------
# 2️⃣ Project Title and Description
# -----------------------------------
st.title("📊 YouTube Channel Performance & Engagement Analytics")

st.markdown(
    """
### 📌 Project Description
This dashboard allows users to analyze basic performance metrics of any YouTube channel.

### 📝 Instructions
1. Enter a valid YouTube Channel ID  
2. Click **Fetch Channel Data**  
3. View channel statistics displayed below  
"""
)

st.divider()

# -----------------------------------
# 3️⃣ Channel ID Input Field
# -----------------------------------
channel_id = st.text_input("Enter YouTube Channel ID")


# -----------------------------------
# 4️⃣ Input Validation Function
# -----------------------------------
def is_valid_channel_id(cid):
    """
    Valid YouTube Channel IDs:
    - Start with 'UC'
    - Are 24 characters long
    """
    pattern = r"^UC[a-zA-Z0-9_-]{22}$"
    return re.match(pattern, cid)


# -----------------------------------
# 5️⃣ Submit Button
# -----------------------------------
if st.button("Fetch Channel Data"):
    # Check if input is empty
    if not channel_id:
        st.error("⚠ Please enter a Channel ID.")

    # Check if format is correct
    elif not is_valid_channel_id(channel_id):
        st.error(
            "⚠ Invalid Channel ID format. It must start with 'UC' and be 24 characters long."
        )

    else:
        # -----------------------------------
        # 6️⃣ Loading Spinner
        # -----------------------------------
        with st.spinner("Fetching data from YouTube API..."):
            df = extract_channel_data(channel_id)

            if df is not None:
                st.success("✅ Data Retrieved Successfully!")

                # -----------------------------------
                # 7️⃣ Display Channel Information
                # Card-like Layout
                # -----------------------------------

                st.subheader("📺 Channel Information")

                col1, col2, col3 = st.columns(3)

                col1.metric("👥 Subscribers", df["subscriber_count"][0])
                col2.metric("🎥 Total Videos", df["video_count"][0])
                col3.metric("👁 Total Views", df["view_count"][0])

                st.markdown("### Channel Name")
                st.write(df["channel_name"][0])

            else:
                st.error("❌ Could not fetch data. Please check Channel ID or API key.")
