import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import time
from data_processing.video_extractor import (
    get_channel_info,
    get_all_video_ids,
    get_video_details
)
from data_processing.data_insertion import store_channel_data
from database.db import get_session
from sqlalchemy import text


# ============================================================
# Page Configuration
# ============================================================
st.set_page_config(page_title="YouTube Dashboard", layout="wide")

st.title("📊 YouTube Channel Performance Dashboard")
st.write("Enter a YouTube Channel ID to fetch and store analytics data.")


# ============================================================
# Channel Input
# ============================================================
channel_id = st.text_input("Enter YouTube Channel ID")
fetch_button = st.button("🚀 Fetch & Store Data")


# ============================================================
# Data Fetching and Storage
# ============================================================
if fetch_button:

    if not channel_id:
        st.error("⚠ Please enter a Channel ID")
    else:
        try:
            progress_text = st.empty()
            progress_bar = st.progress(0)

            # -------------------------
            # Step 1: Fetch Channel
            # -------------------------
            progress_text.text("🔄 Fetching Channel Data...")
            progress_bar.progress(20)

            channel_data = get_channel_info(channel_id)
            time.sleep(0.5)

            if not channel_data:
                st.error("❌ Invalid Channel ID or API Error")
                st.stop()

            # -------------------------
            # Step 2: Fetch Video IDs
            # -------------------------
            progress_text.text("🎬 Fetching Video IDs...")
            progress_bar.progress(40)

            video_ids = get_all_video_ids(channel_id)
            
            if not video_ids:
                st.warning("⚠ No videos found for this channel")
                st.stop()
            
            time.sleep(0.5)

            # -------------------------
            # Step 3: Fetch Video Metadata
            # -------------------------
            progress_text.text("📊 Fetching Video Metadata...")
            progress_bar.progress(70)

            videos_list = get_video_details(video_ids)
            time.sleep(0.5)

            # -------------------------
            # Step 4: Prepare Data for Database
            # -------------------------
            progress_text.text("💾 Preparing Data...")
            progress_bar.progress(80)

            # Convert channel data to match database schema
            channel_db_data = {
                "channel_id": channel_data["channel_id"],
                "channel_name": channel_data["channel_name"],
                "description": channel_data.get("description", ""),
                "subscriber_count": channel_data.get("subscriber_count", 0),
                "view_count": channel_data.get("view_count", 0),
                "video_count": channel_data.get("video_count", 0),
                "published_at": channel_data.get("published_at", ""),
                "thumbnail_url": ""
            }

            # Convert videos to match database schema (use view_count, like_count, comment_count)
            videos_db_data = []
            for video in videos_list:
                videos_db_data.append({
                    "video_id": video["video_id"],
                    "title": video.get("title", ""),
                    "published_at": video.get("published_at", ""),
                    "duration": video.get("duration", 0),
                    "view_count": video.get("view_count", 0),
                    "like_count": video.get("like_count", 0),
                    "comment_count": video.get("comment_count", 0)
                })

            # -------------------------
            # Step 5: Store in Database
            # -------------------------
            progress_text.text("💾 Storing Data in Database...")
            progress_bar.progress(90)

            # Store using the data insertion module
            result = store_channel_data(channel_db_data, videos_db_data)

            progress_bar.progress(100)
            progress_text.text("✅ Process Completed Successfully!")

            # -------------------------
            # Success Message
            # -------------------------
            st.success("🎉 Channel data stored successfully!")

            # -------------------------
            # Data Summary
            # -------------------------
            st.subheader("📌 Data Summary")

            col1, col2, col3 = st.columns(3)
            col1.metric("Channel Name", channel_data['channel_name'])
            col2.metric("Subscribers", f"{channel_data['subscriber_count']:,}")
            col3.metric("Total Videos", channel_data['video_count'])
            
            st.write(f"**Videos Processed:** {len(videos_list)}")
            st.write(f"**Videos Stored:** {len(videos_list)}")
            st.write(f"**Total Views:** {channel_data['view_count']:,}")
            
        except Exception as e:
            st.error(f"❌ Something went wrong: {str(e)}")
            import traceback
            st.code(traceback.format_exc())


# ============================================================
# Recently Analyzed Channels
# ============================================================
st.markdown("---")
st.subheader("🕒 Recently Analyzed Channels")

try:
    session = get_session()
    
    # Get recent channels
    query = text("""
        SELECT name, subscribers, total_videos, total_views
        FROM channels
        ORDER BY id DESC
        LIMIT 10
    """)
    result = session.execute(query).fetchall()
    session.close()
    
    if result:
        for ch in result:
            with st.expander(f"📺 {ch[0]}"):
                subscribers = ch[1] if ch[1] is not None else 0
                videos = ch[2] if ch[2] is not None else 0
                views = ch[3] if ch[3] is not None else 0
                st.write(f"**Subscribers:** {subscribers:,}")
                st.write(f"**Videos:** {videos:,}")
                st.write(f"**Total Views:** {views:,}")
    else:
        st.info("No channels analyzed yet. Enter a Channel ID above to get started!")
        
except Exception as e:
    st.error(f"Error loading channels: {str(e)}")


# ============================================================
# Stored Videos Preview
# ============================================================
st.markdown("---")
st.subheader("🎬 Recent Videos in Database")

try:
    session = get_session()
    
    # Get recent videos - use view_count, like_count instead of views, likes
    query = text("""
        SELECT v.title, v.view_count, v.like_count, c.name as channel_name
        FROM videos v
        LEFT JOIN channels c ON v.channel_uid = c.channel_uid
        ORDER BY v.id DESC
        LIMIT 20
    """)
    result = session.execute(query).fetchall()
    session.close()
    
    if result:
        for video in result:
            with st.expander(f"📌 {video[0]}"):
                st.write(f"**Channel:** {video[3]}")
                views_val = video[1] if video[1] is not None else 0
                likes_val = video[2] if video[2] is not None else 0
                st.write(f"👁 Views: {views_val:,}")
                st.write(f"👍 Likes: {likes_val:,}")
    else:
        st.info("No videos in database yet!")
        
except Exception as e:
    st.error(f"Error loading videos: {str(e)}")
