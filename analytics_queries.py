import pandas as pd
from sqlalchemy import text
from database.db import get_session
from streamlit import cache_data
from utils.error_handler import safe_db_exec, friendly_error, logger


@cache_data(ttl=600)
def top_10_most_viewed():
    session = get_session()
    df = safe_db_exec(
        session,
        """
        SELECT v.title, c.name as channel_name, v.view_count, v.like_count, v.comment_count,
        CASE WHEN v.view_count > 0 THEN ROUND(((v.like_count + v.comment_count) * 100.0 / v.view_count), 2) ELSE 0 END as engagement_rate
        FROM videos v JOIN channels c ON v.channel_uid = c.channel_uid 
        ORDER BY v.view_count DESC LIMIT 10
    """,
        error_msg="Failed to load top videos",
    )
    session.close()
    return df


@cache_data(ttl=600)
def engagement_rate():
    session = get_session()
    df = pd.read_sql(
        text(
            """
        SELECT c.name, 
        ROUND(AVG(CASE WHEN v.view_count > 0 THEN ((v.like_count + v.comment_count) * 100.0 / v.view_count) ELSE 0 END), 2) as avg_engagement_rate
        FROM channels c LEFT JOIN videos v ON c.channel_uid = v.channel_uid 
        GROUP BY c.channel_uid, c.name 
        ORDER BY avg_engagement_rate DESC
    """
        ),
        session.bind,
    )
    session.close()
    return df


@cache_data(ttl=600)
def get_filtered_videos(filters={}, limit=100):
    session = get_session()
    sql = """
        SELECT v.video_id, v.title, v.view_count, v.like_count, v.comment_count, v.published_at, v.duration / 60.0 as duration_min, 
        c.name as channel_name, 
        CASE WHEN v.view_count > 0 THEN ROUND(((v.like_count + v.comment_count) * 100.0 / v.view_count), 2) ELSE 0 END as engagement_rate
        FROM videos v JOIN channels c ON v.channel_uid = c.channel_uid
    """
    params = {}
    if "search" in filters and filters["search"]:
        sql += " AND v.title LIKE :search"
        params["search"] = "%" + filters["search"] + "%"
    sql += " ORDER BY v.view_count DESC LIMIT :limit"
    params["limit"] = limit
    df = pd.read_sql(text(sql), session.bind, params=params)
    session.close()
    return df


@cache_data(ttl=600)
def get_channel_metrics(channel_uids):
    session = get_session()
    if channel_uids:
        uids_str = tuple(channel_uids[:5])
        sql = """
            SELECT c.channel_uid, c.name, COALESCE(MAX(c.subscribers), 0) as subscribers, 
            COALESCE(SUM(v.view_count), 0) as total_video_views, COUNT(v.video_id) as total_videos, 
            CASE WHEN SUM(v.view_count) > 0 THEN ROUND(AVG((COALESCE(v.like_count,0) + COALESCE(v.comment_count,0)) * 100.0 / v.view_count), 2) ELSE 0 END as avg_engagement_rate
            FROM channels c LEFT JOIN videos v ON c.channel_uid = v.channel_uid 
            WHERE c.channel_uid IN :uids
            GROUP BY c.channel_uid, c.name ORDER BY c.name
        """
        df = pd.read_sql(text(sql), session.bind, {"uids": uids_str})
    else:
        df = pd.read_sql(
            text(
                """
            SELECT c.channel_uid, c.name, COALESCE(MAX(c.subscribers), 0) as subscribers, 
            COALESCE(SUM(v.view_count), 0) as total_video_views, COUNT(v.video_id) as total_videos, 
            CASE WHEN SUM(v.view_count) > 0 THEN ROUND(AVG((COALESCE(v.like_count,0) + COALESCE(v.comment_count,0)) * 100.0 / v.view_count), 2) ELSE 0 END as avg_engagement_rate
            FROM channels c LEFT JOIN videos v ON c.channel_uid = v.channel_uid 
            GROUP BY c.channel_uid, c.name ORDER BY c.name
        """
            ),
            session.bind,
        )
    session.close()
    return df


@cache_data(ttl=600)
def get_leaderboard(metric="subscribers"):
    session = get_session()
    if metric == "total_video_views":
        df = pd.read_sql(
            text(
                """
            SELECT c.channel_uid, c.name, COALESCE(MAX(c.subscribers), 0) as subscribers, 
            COALESCE(SUM(v.view_count), 0) as total_video_views, COUNT(v.video_id) as total_videos, 
            CASE WHEN SUM(v.view_count) > 0 THEN ROUND(AVG((COALESCE(v.like_count,0) + COALESCE(v.comment_count,0)) * 100.0 / v.view_count), 2) ELSE 0 END as avg_engagement_rate
            FROM channels c LEFT JOIN videos v ON c.channel_uid = v.channel_uid 
            GROUP BY c.channel_uid, c.name ORDER BY total_video_views DESC LIMIT 50
        """
            ),
            session.bind,
        )
    elif metric == "avg_engagement_rate":
        df = pd.read_sql(
            text(
                """
            SELECT c.channel_uid, c.name, COALESCE(MAX(c.subscribers), 0) as subscribers, 
            COALESCE(SUM(v.view_count), 0) as total_video_views, COUNT(v.video_id) as total_videos, 
            ROUND(AVG(CASE WHEN v.view_count > 0 THEN ((v.like_count + v.comment_count) * 100.0 / v.view_count) ELSE 0 END), 2) as avg_engagement_rate
            FROM channels c LEFT JOIN videos v ON c.channel_uid = v.channel_uid 
            GROUP BY c.channel_uid, c.name HAVING avg_engagement_rate > 0 ORDER BY avg_engagement_rate DESC LIMIT 50
        """
            ),
            session.bind,
        )
    else:
        df = pd.read_sql(
            text(
                """
            SELECT c.channel_uid, c.name, COALESCE(MAX(c.subscribers), 0) as subscribers, 
            COALESCE(SUM(v.view_count), 0) as total_video_views, COUNT(v.video_id) as total_videos, 
            CASE WHEN SUM(v.view_count) > 0 THEN ROUND(AVG((COALESCE(v.like_count,0) + COALESCE(v.comment_count,0)) * 100.0 / v.view_count), 2) ELSE 0 END as avg_engagement_rate
            FROM channels c LEFT JOIN videos v ON c.channel_uid = v.channel_uid 
            GROUP BY c.channel_uid, c.name ORDER BY subscribers DESC LIMIT 50
        """
            ),
            session.bind,
        )
    session.close()
    return df
