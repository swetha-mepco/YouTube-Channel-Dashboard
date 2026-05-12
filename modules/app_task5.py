import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
from data_processing.video_extractor import extract_channel_videos

st.set_page_config(page_title="YouTube Video Dashboard", layout="wide")

# -------------------- Header --------------------
st.title("YouTube Channel Video Dashboard")
st.markdown(
    """
Enter a YouTube Channel ID to fetch **all video metadata** including views, likes, comments, duration, and thumbnails.
"""
)

# -------------------- Input --------------------
channel_id = st.text_input("Enter YouTube Channel ID", "")

# -------------------- Submit Button --------------------
if st.button("Fetch Video Data"):
    if not channel_id:
        st.warning("⚠ Please enter a Channel ID!")
    else:
        with st.spinner("Fetching videos... this may take a few seconds"):
            df = extract_channel_videos(channel_id)

        if df.empty:
            st.error("❌ No videos found or error in API.")
        else:
            st.success(f"✅ Fetched {len(df)} videos!")

            # -------------------- Display Video Cards --------------------
            st.subheader("Videos")
            for index, row in df.iterrows():
                st.markdown("---")
                col1, col2 = st.columns([1, 3])

                with col1:
                    st.image(row["thumbnail"], width=120)

                with col2:
                    st.markdown(f"**Title:** {row['title']}")
                    st.markdown(f"**Published At:** {row['published_at']}")
                    st.markdown(
                        f"**Views:** {row['view_count']:,}  |  **Likes:** {row['like_count']:,}  |  **Comments:** {row['comment_count']:,}"
                    )
                    st.markdown(f"**Duration:** {row['duration']}")
