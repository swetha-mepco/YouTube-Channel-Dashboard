# analytics_queries.py
from sqlalchemy import text
import pandas as pd
from database.db import get_session

# ---------------------------------------
# 1️⃣ Top 10 Most Viewed Videos
# ---------------------------------------
def top_10_most_viewed():
    """
    Returns the top 10 videos ordered by view count descending.
    """
    session = get_session()
    query = text("""
        SELECT title, channel_uid, view_count
        FROM videos
        ORDER BY view_count DESC
        LIMIT 10
    """)
    result = session.execute(query).fetchall()
    session.close()
    return pd.DataFrame(result, columns=["Title", "Channel_UID", "View_Count"])


# ---------------------------------------
# 2️⃣ Average Video Duration Per Channel
# ---------------------------------------
def avg_video_duration_per_channel():
    """
    Returns average duration (in seconds) of videos grouped by channel.
    """
    session = get_session()
    query = text("""
        SELECT channel_uid, AVG(duration) AS avg_duration_seconds, COUNT(*) AS total_videos
        FROM videos
        GROUP BY channel_uid
        ORDER BY avg_duration_seconds DESC
    """)
    result = session.execute(query).fetchall()
    session.close()
    return pd.DataFrame(result, columns=["Channel_UID", "Avg_Duration_Sec", "Total_Videos"])


# ---------------------------------------
# 3️⃣ Engagement Rate Calculation
# ---------------------------------------
def engagement_rate():
    """
    Calculates engagement rate for each video as:
        (likes + comments) / views * 100
    """
    session = get_session()
    query = text("""
        SELECT 
            title,
            channel_uid,
            view_count,
            like_count,
            comment_count,
            ((like_count + comment_count)/NULLIF(view_count,0))*100 AS engagement_rate
        FROM videos
        ORDER BY engagement_rate DESC
    """)
    result = session.execute(query).fetchall()
    session.close()
    return pd.DataFrame(result, columns=[
        "Title", "Channel_UID", "Views", "Likes", "Comments", "Engagement_Rate(%)"
    ])


# ---------------------------------------
# 4️⃣ Videos With Highest Engagement
# ---------------------------------------
def top_videos_by_engagement(limit=10):
    """
    Returns top videos ranked by engagement rate.
    """
    session = get_session()
    query = text(f"""
        SELECT 
            title,
            channel_uid,
            view_count,
            like_count,
            comment_count,
            ((like_count + comment_count)/NULLIF(view_count,0))*100 AS engagement_rate
        FROM videos
        ORDER BY engagement_rate DESC
        LIMIT {limit}
    """)
    result = session.execute(query).fetchall()
    session.close()
    return pd.DataFrame(result, columns=[
        "Title", "Channel_UID", "Views", "Likes", "Comments", "Engagement_Rate(%)"
    ])


# ---------------------------------------
# 5️⃣ Posting Frequency Analysis
# ---------------------------------------

def posting_frequency():
    session = get_session()
    query = text("""
        SELECT
            channel_uid,
            COUNT(*) AS total_videos,
            MIN(published_at) AS first_video_date,
            MAX(published_at) AS last_video_date,
            ROUND(COUNT(*) / NULLIF(DATEDIFF(MAX(published_at), MIN(published_at)),0),2) AS avg_posts_per_day
        FROM videos
        GROUP BY channel_uid
        ORDER BY avg_posts_per_day DESC
    """)
    result = session.execute(query).fetchall()
    session.close()
    return pd.DataFrame(result, columns=["Channel_UID", "Total_Videos", "First_Video_Date", "Last_Video_Date", "Avg_Posts_Per_Day"])

# ---------------------------------------
# 6️⃣ Monthly Upload Trends
# ---------------------------------------
def monthly_upload_trends():
    """
    Returns number of videos uploaded per month for all channels.
    """
    session = get_session()
    query = text("""
        SELECT 
            DATE_FORMAT(published_at, '%Y-%m') AS month,
            COUNT(*) AS videos_uploaded
        FROM videos
        GROUP BY month
        ORDER BY month ASC
    """)
    result = session.execute(query).fetchall()
    session.close()
    return pd.DataFrame(result, columns=["Month", "Videos_Uploaded"])
