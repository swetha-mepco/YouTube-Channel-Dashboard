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
from database.db import get_session
from sqlalchemy import text


# ============================================================
# 1️⃣ Engagement Rate Calculation
# ============================================================
def calculate_engagement_rate(df):
    """
    Calculate engagement rate for each video.
    Formula: ((Likes + Comments) / Views) * 100
    
    Args:
        df: DataFrame with 'view_count', 'like_count', 'comment_count'
    
    Returns:
        DataFrame with added 'engagement_rate' column
    """
    df = df.copy()
    
    # Avoid division by zero
    df['engagement_rate'] = np.where(
        df['view_count'] > 0,
        ((df['like_count'] + df['comment_count']) / df['view_count']) * 100,
        0
    )
    
    return df


# ============================================================
# 2️⃣ Average Views Per Video
# ============================================================
def calculate_avg_views_per_video(df):
    """
    Calculate average views per video for a channel or overall.
    
    Returns:
        Float: Average views per video
    """
    if df.empty or 'view_count' not in df.columns:
        return 0
    
    return df['view_count'].mean()


# ============================================================
# 3️⃣ Subscriber to View Ratio
# ============================================================
def calculate_subscriber_to_view_ratio(total_views, total_subscribers):
    """
    Calculate subscriber to view ratio.
    Formula: Total Views / Total Subscribers
    
    Args:
        total_views: Total channel views
        total_subscribers: Total subscriber count
    
    Returns:
        Float: Subscriber to view ratio
    """
    if total_subscribers == 0:
        return 0
    
    return total_views / total_subscribers


# ============================================================
# 4️⃣ Content Performance Score
# ============================================================
def calculate_content_performance_score(df):
    """
    Calculate a composite performance score for each video.
    Score considers: views, likes, comments, and engagement rate.
    
    Formula: Normalized weighted sum of metrics
    
    Args:
        df: DataFrame with video metrics
    
    Returns:
        DataFrame with added 'performance_score' column
    """
    df = df.copy()
    
    # Normalize each metric (0-1 scale)
    def normalize(series):
        if series.max() == series.min():
            return pd.Series([0.5] * len(series), index=series.index)
        return (series - series.min()) / (series.max() - series.min())
    
    # Calculate normalized values
    df['views_norm'] = normalize(df['view_count'])
    df['likes_norm'] = normalize(df['like_count'])
    df['comments_norm'] = normalize(df['comment_count'])
    df['engagement_norm'] = normalize(df['engagement_rate'])
    
    # Weighted performance score (40% views, 30% likes, 15% comments, 15% engagement)
    df['performance_score'] = (
        df['views_norm'] * 0.40 +
        df['likes_norm'] * 0.30 +
        df['comments_norm'] * 0.15 +
        df['engagement_norm'] * 0.15
    ) * 100  # Convert to 0-100 scale
    
    # Drop temporary columns
    df = df.drop(columns=['views_norm', 'likes_norm', 'comments_norm', 'engagement_norm'])
    
    return df


# ============================================================
# 5️⃣ Top Performing Content Analysis
# ============================================================
def get_top_performing_content(df, metric='performance_score', top_n=10):
    """
    Get top performing videos based on a specific metric.
    
    Args:
        df: DataFrame with video metrics
        metric: Metric to sort by ('views', 'engagement_rate', 'performance_score')
        top_n: Number of top videos to return
    
    Returns:
        DataFrame: Top N performing videos
    """
    if df.empty or metric not in df.columns:
        return pd.DataFrame()
    
    return df.nlargest(top_n, metric)


# ============================================================
# 6️⃣ Optimal Posting Time Analysis
# ============================================================
def analyze_optimal_posting_time(df):
    """
    Analyze which hours of the day give the highest average views.
    
    Args:
        df: DataFrame with 'published_at' and 'view_count' columns
    
    Returns:
        DataFrame: Average views by hour
    """
    if df.empty or 'published_at' not in df.columns:
        return pd.DataFrame()
    
    df = df.copy()
    
    # Convert published_at to datetime if not already
    df['published_at'] = pd.to_datetime(df['published_at'])
    
    # Extract hour
    df['publish_hour'] = df['published_at'].dt.hour
    
    # Calculate average views by hour
    hourly_avg = df.groupby('publish_hour')['view_count'].mean().reset_index()
    hourly_avg.columns = ['Hour', 'Avg_Views']
    
    # Sort by average views descending
    hourly_avg = hourly_avg.sort_values('Avg_Views', ascending=False)
    
    return hourly_avg


# ============================================================
# 7️⃣ Day of Week Analysis
# ============================================================
def analyze_day_of_week(df):
    """
    Analyze which days of the week have the highest upload frequency and views.
    
    Args:
        df: DataFrame with 'published_at' and 'view_count' columns
    
    Returns:
        DataFrame: Statistics by day of week
    """
    if df.empty or 'published_at' not in df.columns:
        return pd.DataFrame()
    
    df = df.copy()
    
    # Convert published_at to datetime if not already
    df['published_at'] = pd.to_datetime(df['published_at'])
    
    # Extract day of week
    df['day_of_week'] = df['published_at'].dt.day_name()
    
    # Calculate statistics by day
    day_stats = df.groupby('day_of_week').agg({
        'view_count': ['mean', 'sum', 'count']
    }).reset_index()
    
    day_stats.columns = ['Day', 'Avg_Views', 'Total_Views', 'Video_Count']
    
    # Sort by video count
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    day_stats['Day'] = pd.Categorical(day_stats['Day'], categories=day_order, ordered=True)
    day_stats = day_stats.sort_values('Day')
    
    return day_stats


# ============================================================
# 8️⃣ Trend Analysis (Daily, Weekly, Monthly)
# ============================================================
def trend_analysis(df, period='monthly'):
    """
    Analyze trends over different time periods.
    
    Args:
        df: DataFrame with 'published_at' and 'view_count' columns
        period: 'daily', 'weekly', or 'monthly'
    
    Returns:
        DataFrame: Trend data
    """
    if df.empty or 'published_at' not in df.columns:
        return pd.DataFrame()
    
    df = df.copy()
    
    # Convert published_at to datetime if not already
    df['published_at'] = pd.to_datetime(df['published_at'])
    
    # Group by period
    if period == 'daily':
        df['period'] = df['published_at'].dt.date
    elif period == 'weekly':
        df['period'] = df['published_at'].dt.to_period('W').astype(str)
    elif period == 'monthly':
        df['period'] = df['published_at'].dt.to_period('M').astype(str)
    
    trend = df.groupby('period').agg({
        'view_count': ['sum', 'mean', 'count'],
        'like_count': 'sum',
        'comment_count': 'sum'
    }).reset_index()
    
    trend.columns = ['Period', 'Total_Views', 'Avg_Views', 'Video_Count', 'Total_Likes', 'Total_Comments']
    
    return trend


# ============================================================
# 9️⃣ Video Performance Benchmark (vs Channel Average)
# ============================================================
def benchmark_videos(df):
    """
    Compare each video's performance against the channel average.
    
    Args:
        df: DataFrame with video metrics
    
    Returns:
        DataFrame with benchmark comparisons
    """
    df = df.copy()
    
    # Calculate channel averages
    avg_views = df['view_count'].mean()
    avg_likes = df['like_count'].mean()
    avg_comments = df['comment_count'].mean()
    avg_engagement = df['engagement_rate'].mean()
    
    # Add benchmark columns
    df['views_vs_avg'] = df['view_count'] - avg_views
    df['likes_vs_avg'] = df['like_count'] - avg_likes
    df['comments_vs_avg'] = df['comment_count'] - avg_comments
    df['engagement_vs_avg'] = df['engagement_rate'] - avg_engagement
    
    # Performance rating
    df['performance_rating'] = df.apply(
        lambda row: 'Above Average' if row['views_vs_avg'] > 0 else 'Below Average',
        axis=1
    )
    
    return df


# ============================================================
# 🔟 Get All Metrics for a Channel
# ============================================================
def get_channel_metrics(channel_uid=None):
    """
    Get all calculated metrics for a channel or all channels.
    
    Args:
        channel_uid: Specific channel UID (optional)
    
    Returns:
        DataFrame: All video metrics with calculations
    """
    session = get_session()
    
    if channel_uid:
        query = text("""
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
        """)
        result = session.execute(query, {"channel_uid": channel_uid})
    else:
        query = text("""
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
        """)
        result = session.execute(query)
    
    df = pd.DataFrame(result.fetchall(), columns=[
        "title", "channel_uid", "view_count", "like_count", 
        "comment_count", "published_at", "subscribers"
    ])
    
    session.close()
    
    if df.empty:
        return df
    
    # Calculate all metrics
    df = calculate_engagement_rate(df)
    df = calculate_content_performance_score(df)
    df = benchmark_videos(df)
    
    return df


# ============================================================
# 1️⃣1️⃣ Get Channel Summary Statistics
# ============================================================
def get_channel_summary(channel_uid):
    """
    Get summary statistics for a channel.
    
    Args:
        channel_uid: Channel UID
    
    Returns:
        Dictionary: Summary statistics
    """
    session = get_session()
    
    # Get channel info
    channel_query = text("""
        SELECT 
            name,
            subscribers,
            total_views,
            total_videos
        FROM channels
        WHERE channel_uid = :channel_uid
    """)
    channel_result = session.execute(channel_query, {"channel_uid": channel_uid}).fetchone()
    
    if not channel_result:
        session.close()
        return None
    
    # Get video stats - use view_count, like_count, comment_count
    video_query = text("""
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
    """)
    video_result = session.execute(video_query, {"channel_uid": channel_uid}).fetchone()
    
    session.close()
    
    # Calculate derived metrics
    total_subscribers = channel_result[1] or 0
    total_views = channel_result[2] or 0
    
    avg_views = video_result[1] or 0
    avg_likes = video_result[2] or 0
    avg_comments = video_result[3] or 0
    
    # Engagement rate
    total_video_views = video_result[4] or 0
    total_likes = video_result[5] or 0
    total_comments = video_result[6] or 0
    
    engagement_rate = ((total_likes + total_comments) / total_video_views * 100) if total_video_views > 0 else 0
    
    # Subscriber to view ratio
    sub_to_view_ratio = calculate_subscriber_to_view_ratio(total_views, total_subscribers)
    
    return {
        "channel_name": channel_result[0],
        "total_subscribers": total_subscribers,
        "total_channel_views": total_views,
        "total_videos": video_result[0] or 0,
        "avg_views_per_video": avg_views,
        "avg_likes_per_video": avg_likes,
        "avg_comments_per_video": avg_comments,
        "engagement_rate": engagement_rate,
        "subscriber_to_view_ratio": sub_to_view_ratio
    }


# ============================================================
# 1️⃣2️⃣ Prepare Data for Visualization
# ============================================================
def prepare_data_for_visualization(df):
    """
    Prepare data in a format suitable for visualization.
    
    Args:
        df: DataFrame with video metrics
    
    Returns:
        DataFrame: Cleaned data ready for charts
    """
    df = df.copy()
    
    # Convert published_at to datetime
    if 'published_at' in df.columns:
        df['published_at'] = pd.to_datetime(df['published_at'])
        
        # Extract date components
        df['year'] = df['published_at'].dt.year
        df['month'] = df['published_at'].dt.month
        df['month_name'] = df['published_at'].dt.month_name()
        df['day'] = df['published_at'].dt.day
        df['day_of_week'] = df['published_at'].dt.day_name()
        df['hour'] = df['published_at'].dt.hour
    
    # Fill NaN values
    df = df.fillna(0)
    
    return df


# ============================================================
# TEST FUNCTION
# ============================================================
if __name__ == "__main__":
    # Test the functions
    print("=" * 50)
    print("Testing Metrics Calculator")
    print("=" * 50)
    
    # Get channel metrics
    df = get_channel_metrics()
    
    if not df.empty:
        print("\n✅ Data loaded successfully!")
        print(f"Total videos: {len(df)}")
        
        # Test engagement rate
        print("\n📊 Engagement Rate Calculation:")
        print(df[['title', 'view_count', 'engagement_rate']].head())
        
        # Test content performance score
        print("\n📈 Content Performance Score:")
        print(df[['title', 'performance_score']].head())
        
        # Test benchmark
        print("\n📉 Video Benchmark:")
        print(df[['title', 'views_vs_avg', 'performance_rating']].head())
        
        # Test optimal posting time
        print("\n⏰ Optimal Posting Time:")
        hourly = analyze_optimal_posting_time(df)
        print(hourly.head())
        
    else:
        print("⚠️ No data found. Please insert data first using Task 8.")
