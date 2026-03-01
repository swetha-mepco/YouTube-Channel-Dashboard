# app/task9.py
import sys
import os

# Add parent folder to Python path so it can find analytics_queries.py
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
from analytics_queries import (
    top_10_most_viewed,
    avg_video_duration_per_channel,
    engagement_rate,
    top_videos_by_engagement,
    posting_frequency,
    monthly_upload_trends
)


# ============================================================
# Page Configuration
# ============================================================
st.set_page_config(page_title="YouTube Analytics Dashboard", layout="wide")
st.title("📊 YouTube Analytics Dashboard - Task 9")
st.markdown("View analytics and insights from stored YouTube data.")
st.markdown("---")


# ============================================================
# Helper Function
# ============================================================
def run_query(query_func, description):
    """Run a query and display results with error handling."""
    try:
        df = query_func()
        if df.empty:
            st.warning(f"⚠️ No data available for {description}")
            return None
        return df
    except Exception as e:
        st.error(f"❌ Error in {description}: {str(e)}")
        return None


# -------------------------------
# 1️⃣ Top 10 Most Viewed Videos
# -------------------------------
st.header("1️⃣ Top 10 Most Viewed Videos")
df_views = run_query(top_10_most_viewed, "Top 10 Most Viewed Videos")
if df_views is not None:
    st.dataframe(df_views, use_container_width=True)
    
    # Show chart
    if not df_views.empty:
        st.bar_chart(df_views.set_index("Title")["View_Count"])


# -------------------------------
# 2️⃣ Average Video Duration Per Channel
# -------------------------------
st.markdown("---")
st.header("2️⃣ Average Video Duration Per Channel")
df_avg_duration = run_query(avg_video_duration_per_channel, "Average Duration")
if df_avg_duration is not None:
    st.dataframe(df_avg_duration, use_container_width=True)


# -------------------------------
# 3️⃣ Engagement Rate per Video
# -------------------------------
st.markdown("---")
st.header("3️⃣ Engagement Rate per Video")
df_engagement = run_query(engagement_rate, "Engagement Rate")
if df_engagement is not None:
    st.dataframe(df_engagement, use_container_width=True)
    
    # Show top 5
    if not df_engagement.empty:
        st.subheader("📈 Top 5 by Engagement")
        st.dataframe(df_engagement.head(5), use_container_width=True)


# -------------------------------
# 4️⃣ Top Videos by Engagement
# -------------------------------
st.markdown("---")
st.header("4️⃣ Top Videos by Engagement")
df_top_engagement = run_query(lambda: top_videos_by_engagement(10), "Top Engagement")
if df_top_engagement is not None:
    st.dataframe(df_top_engagement, use_container_width=True)


# -------------------------------
# 5️⃣ Posting Frequency Analysis
# -------------------------------
st.markdown("---")
st.header("5️⃣ Posting Frequency Analysis")
df_posting = run_query(posting_frequency, "Posting Frequency")
if df_posting is not None:
    st.dataframe(df_posting, use_container_width=True)


# -------------------------------
# 6️⃣ Monthly Upload Trends
# -------------------------------
st.markdown("---")
st.header("6️⃣ Monthly Upload Trends")
df_monthly = run_query(monthly_upload_trends, "Monthly Trends")
if df_monthly is not None:
    st.dataframe(df_monthly, use_container_width=True)
    
    # Show chart
    if not df_monthly.empty:
        st.line_chart(df_monthly.set_index("Month")["Videos_Uploaded"])


# ============================================================
# Footer
# ============================================================
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        <p>📊 YouTube Analytics Dashboard | Task 9 - SQL Analytics</p>
    </div>
    """,
    unsafe_allow_html=True
)
