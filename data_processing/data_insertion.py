from database.db import get_session
from database.models import Channel, Video
from utils.error_handler import safe_session, logger
from datetime import datetime


# -----------------------------
# Helper Function: Convert ISO date to MySQL format
# -----------------------------
def convert_to_mysql_datetime(iso_date):
    """
    Convert ISO format date (e.g., '2016-11-15T09:25:37Z') to MySQL datetime format.
    """
    if not iso_date:
        return None

    try:
        # YouTube API returns: '2016-11-15T09:25:37Z'
        # Convert to: '2016-11-15 09:25:37'
        dt = datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception as e:
        logger.error(f"Date conversion error: {e}")
        return None


# -----------------------------
# Check if Channel Exists
# -----------------------------
def channel_exists(channel_uid):
    with safe_session("Failed to check channel"):
        session = get_session()
        channel = session.query(Channel).filter_by(channel_uid=channel_uid).first()
        return channel is not None


# -----------------------------
# Insert or Update Channel
# -----------------------------
def insert_or_update_channel(channel_data):
    channel_dict = {
        "channel_uid": channel_data.get("channel_id"),
        "name": channel_data.get("channel_name"),
        "description": channel_data.get("description", ""),
        "subscribers": channel_data.get("subscriber_count", 0),
        "total_views": channel_data.get("view_count", 0),
        "total_videos": channel_data.get("video_count", 0),
        "created_at": convert_to_mysql_datetime(channel_data.get("published_at")),
        "thumbnail_url": channel_data.get("thumbnail_url", ""),
    }

    with safe_session("Failed to upsert channel"):
        session = get_session()
        existing_channel = (
            session.query(Channel)
            .filter_by(channel_uid=channel_dict["channel_uid"])
            .first()
        )

        if existing_channel:
            # UPDATE (Upsert)
            for key, value in channel_dict.items():
                setattr(existing_channel, key, value)
        else:
            # INSERT
            new_channel = Channel(**channel_dict)
            session.add(new_channel)


# -----------------------------
# Insert or Update Video
# -----------------------------
def insert_or_update_video(video_data):
    video_dict = {
        "video_id": video_data.get("video_id"),
        "channel_uid": video_data.get("channel_id"),
        "title": video_data.get("title", ""),
        "published_at": convert_to_mysql_datetime(video_data.get("published_at")),
        "duration": video_data.get("duration", 0),
        "view_count": video_data.get("view_count", 0),
        "like_count": video_data.get("like_count", 0),
        "comment_count": video_data.get("comment_count", 0),
    }

    with safe_session("Failed to upsert video"):
        session = get_session()
        existing_video = (
            session.query(Video).filter_by(video_id=video_dict["video_id"]).first()
        )

        if existing_video:
            # UPDATE video statistics
            for key, value in video_dict.items():
                setattr(existing_video, key, value)
        else:
            # INSERT
            new_video = Video(**video_dict)
            session.add(new_video)


# -----------------------------
# Store Complete Channel Data
# -----------------------------
def store_channel_data(channel_data, videos_list):
    try:
        # 1️⃣ Insert / Update Channel
        insert_or_update_channel(channel_data)

        # 2️⃣ Insert / Update Videos
        channel_id = channel_data.get("channel_id")
        for video in videos_list:
            video["channel_id"] = channel_id  # Add channel_id to each video
            insert_or_update_video(video)

        logger.info(
            f"Stored channel '{channel_data.get('channel_name')}' with {len(videos_list)} videos"
        )
        return {
            "channel_name": channel_data.get("channel_name"),
            "videos_processed": len(videos_list),
        }
    except Exception as e:
        logger.error(f"Store channel data error: {e}")
        return None
