"""
Task 10: Data Transformation and Metrics Calculation
=====================================================
This module calculates derived metrics and KPIs from raw YouTube data.

Derived Metrics:
- Engagement Rate: (likes + comments) / views * 100
- Average Views per Video
- Subscriber-to-View Ratio
- Content Performance Score
- Video Performance Benchmark vs Channel Average
"""

import pandas as pd
import numpy as np
from utils.error_handler import safe_db_query, safe_session, logger, empty_state
from sqlalchemy import text
from database.db import get_session


# ============================================================
# 1️⃣ Engagement Rate Calculation
# ============================================================
def calculate_engagement_rate(df):
    """
    Calculate engagement rate for each video.
    Formula: ((Likes + Comments) / Views) * 100
    """
    df = df.copy()

    # Avoid division by zero
    df["engagement_rate"] = np.where(
        df["view_count"] > 0,
        ((df["like_count"] + df["comment_count"]) / df["view_count"]) * 100,
        0,
    )

    return df


# ============================================================
# 2️⃣ Average Views Per Video
# ============================================================
def calculate_avg_views_per_video(df):
    if df.empty or "view_count" not in df.columns:
        return 0
    return df["view_count"].mean()


# ============================================================
# 3️⃣ Subscriber to View Ratio
# ============================================================
def calculate_subscriber_to_view_ratio(total_views, total_subscribers):
    if total_subscribers == 0:
        return 0
    return total_views / total_subscribers


# ============================================================
# 4️⃣ Content Performance Score
# ============================================================
def calculate_content_performance_score(df):
    df = df.copy()

    # Normalize each metric (0-1 scale)
    def normalize(series):
        if series.max() == series.min():
            return pd.Series([0.5] * len(series), index=series.index)
        return (series - series.min()) / (series.max() - series.min())

    # Calculate normalized values
    df["views_norm"] = normalize(df["view_count"])
    df["likes_norm"] = normalize(df["like_count"])
    df["comments_norm"] = normalize(df["comment_count"])
    df["engagement_norm"] = normalize(df["engagement_rate"])

    # Weighted performance score (40% views, 30% likes, 15% comments, 15% engagement)
    df["performance_score"] = (
        df["views_norm"] * 0.40
        + df["likes_norm"] * 0.30
        + df["comments_norm"] * 0.15
        + df["engagement_norm"] * 0.15
    ) * 100  # Convert to 0-100 scale

    # Drop temporary columns
    df = df.drop(
        columns=["views_norm", "likes_norm", "comments_norm", "engagement_norm"]
    )

    return df


# ============================================================
# 5️⃣ Top Performing Content Analysis
# ============================================================
def get_top_performing_content(df, metric="performance_score", top_n=10):
    if df.empty or metric not in df.columns:
        return pd.DataFrame()
    return df.nlargest(top_n, metric)


# ============================================================
# 6️⃣ Optimal Posting Time Analysis
# ============================================================
def analyze_optimal_posting_time(df):
    if df.empty or "published_at" not in df.columns:
        return pd.DataFrame()

    df = df.copy()
    df["published_at"] = pd.to_datetime(df["published_at"])
    df["publish_hour"] = df["published_at"].dt.hour

    hourly_avg = df.groupby("publish_hour")["view_count"].mean().reset_index()
    hourly_avg.columns = ["Hour", "Avg_Views"]
    hourly_avg = hourly_avg.sort_values("Avg_Views", ascending=False)

    return hourly_avg


# ============================================================
# 7️⃣ Day of Week Analysis
# ============================================================
def analyze_day_of_week(df):
    if df.empty or "published_at" not in df.columns:
        return pd.DataFrame()

    df = df.copy()
    df["published_at"] = pd.to_datetime(df["published_at"])
    df["day_of_week"] = df["published_at"].dt.day_name()

    day_stats = (
        df.groupby("day_of_week")
        .agg({"view_count": ["mean", "sum", "count"]})
        .reset_index()
    )

    day_stats.columns = ["Day", "Avg_Views", "Total_Views", "Video_Count"]

    day_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    day_stats["Day"] = pd.Categorical(
        day_stats["Day"], categories=day_order, ordered=True
    )
    day_stats = day_stats.sort_values("Day")

    return day_stats


# ============================================================
# 8️⃣ Trend Analysis (Daily, Weekly, Monthly)
# ============================================================
def trend_analysis(df, period="monthly"):
    if df.empty or "published_at" not in df.columns:
        return pd.DataFrame()

    df = df.copy()
    df["published_at"] = pd.to_datetime(df["published_at"])

    if period == "daily":
        df["period"] = df["published_at"].dt.date
    elif period == "weekly":
        df["period"] = df["published_at"].dt.to_period("W").astype(str)
    elif period == "monthly":
        df["period"] = df["published_at"].dt.to_period("M").astype(str)

    trend = (
        df.groupby("period")
        .agg(
            {
                "view_count": ["sum", "mean", "count"],
                "like_count": "sum",
                "comment_count": "sum",
            }
        )
        .reset_index()
    )

    trend.columns = [
        "Period",
        "Total_Views",
        "Avg_Views",
        "Video_Count",
        "Total_Likes",
        "Total_Comments",
    ]

    return trend


# ============================================================
# 9️⃣ Video Performance Benchmark (vs Channel Average)
# ============================================================
def benchmark_videos(df):
    df = df.copy()

    # Calculate channel averages
    avg_views = df["view_count"].mean()
    avg_likes = df["like_count"].mean()
    avg_comments = df["comment_count"].mean()
    avg_engagement = df["engagement_rate"].mean()

    # Add benchmark columns
    df["views_vs_avg"] = df["view_count"] - avg_views
    df["likes_vs_avg"] = df["like_count"] - avg_likes
    df["comments_vs_avg"] = df["comment_count"] - avg_comments
    df["engagement_vs_avg"] = df["engagement_rate"] - avg_engagement

    # Performance rating
    df["performance_rating"] = df.apply(
        lambda row: "Above Average" if row["views_vs_avg"] > 0 else "Below Average",
        axis=1,
    )

    return df


# ============================================================
# 🔟 Get All Metrics for a Channel (Safe DB)
# ============================================================
def get_channel_metrics(channel_uid=None):
    """
    Get all calculated metrics for a channel or all channels.
    """
    if channel_uid:
        query = """
            SELECT 
                v.title,
                v.channel_uid,
                v.view_count,
                v.like_count,
                v.comment_count,
                v.published_at,
                c.subscribers
            FROM videos v
            LEFT JOIN channels c ON v.channel_uid = c.channel_uid
            WHERE v.channel_uid = :channel_uid
        """
        df = safe_db_query(
            query, {"channel_uid": channel_uid}, "Failed to load channel metrics"
        )
    else:
        query = """
            SELECT 
                v.title,
                v.channel_uid,
                v.view_count,
                v.like_count,
                v.comment_count,
                v.published_at,
                c.subscribers
            FROM videos v
            LEFT JOIN channels c ON v.channel_uid = c.channel_uid
        """
        df = safe_db_query(query, error_msg="Failed to load metrics")

    if df.empty:
        empty_state("Metrics Data", "No video data found.")
        return df

    # Calculate all metrics
    df = calculate_engagement_rate(df)
    df = calculate_content_performance_score(df)
    df = benchmark_videos(df)

    return df


# ============================================================
# 1️⃣1️⃣ Get Channel Summary Statistics (Safe)
# ============================================================
def get_channel_summary(channel_uid):
    """
    Get summary statistics for a channel.
    """
    channel_query = """
        SELECT 
            name,
            subscribers,
            total_views,
            total_videos
        FROM channels
        WHERE channel_uid = :channel_uid
    """
    df_channel = (
        safe_db_query(
            channel_query,
            {"channel_uid": channel_uid},
            "Failed to load channel summary",
        ).iloc[0]
        if not safe_db_query(channel_query, {"channel_uid": channel_uid}).empty
        else None
    )

    if df_channel is None:
        return None

    video_query = """
        SELECT 
            COUNT(*) as total_videos,
            AVG(view_count) as avg_views,
            AVG(like_count) as avg_likes,
            AVG(comment_count) as avg_comments,
            SUM(view_count) as total_video_views,
            SUM(like_count) as total_likes,
            SUM(comment_count) as total_comments
        FROM videos
        WHERE channel_uid = :channel_uid
    """
    df_video = safe_db_query(
        video_query, {"channel_uid": channel_uid}, "Failed to load video stats"
    )

    if df_video.empty:
        return None

    video_result = df_video.iloc[0]

    # Calculate derived metrics
    total_subscribers = int(df_channel["subscribers"] or 0)
    total_views = int(df_channel["total_views"] or 0)

    avg_views = float(video_result["avg_views"] or 0)
    avg_likes = float(video_result["avg_likes"] or 0)
    avg_comments = float(video_result["avg_comments"] or 0)

    total_video_views = float(video_result["total_video_views"] or 0)
    total_likes = float(video_result["total_likes"] or 0)
    total_comments = float(video_result["total_comments"] or 0)

    engagement_rate = (
        ((total_likes + total_comments) / total_video_views * 100)
        if total_video_views > 0
        else 0
    )

    sub_to_view_ratio = calculate_subscriber_to_view_ratio(
        total_views, total_subscribers
    )

    return {
        "channel_name": df_channel["name"],
        "total_subscribers": total_subscribers,
        "total_channel_views": total_views,
        "total_videos": int(video_result["total_videos"] or 0),
        "avg_views_per_video": avg_views,
        "avg_likes_per_video": avg_likes,
        "avg_comments_per_video": avg_comments,
        "engagement_rate": engagement_rate,
        "subscriber_to_view_ratio": sub_to_view_ratio,
    }


# ============================================================
# 1️⃣2️⃣ Prepare Data for Visualization
# ============================================================
def prepare_data_for_visualization(df):
    df = df.copy()

    if "published_at" in df.columns:
        df["published_at"] = pd.to_datetime(df["published_at"])
        df["year"] = df["published_at"].dt.year
        df["month"] = df["published_at"].dt.month
        df["month_name"] = df["published_at"].dt.month_name()
        df["day"] = df["published_at"].dt.day
        df["day_of_week"] = df["published_at"].dt.day_name()
        df["hour"] = df["published_at"].dt.hour

    df = df.fillna(0)

    return df


# ============================================================
# TEST FUNCTION (Safe)
# ============================================================
if __name__ == "__main__":
    print("=" * 50)
    print("Testing Metrics Calculator")
    print("=" * 50)

    df = get_channel_metrics()

    if not df.empty:
        print("\n✅ Data loaded successfully!")
        print(f"Total videos: {len(df)}")
        print("\n📊 Sample engagement rate:")
        print(df[["title", "view_count", "engagement_rate"]].head())
    else:
        print("⚠️ No data found. Please insert data first using Task 8.")
