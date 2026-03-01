from database.db import get_session
from database.models import Channel, Video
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
        dt = datetime.fromisoformat(iso_date.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except:
        return None


# -----------------------------
# Check if Channel Exists
# -----------------------------
def channel_exists(channel_uid):
    session = get_session()
    channel = session.query(Channel).filter_by(channel_uid=channel_uid).first()
    session.close()
    return channel is not None


# -----------------------------
# Insert or Update Channel
# -----------------------------
def insert_or_update_channel(channel_data):
    session = get_session()

    # Map keys from video_extractor to database columns
    channel_dict = {
        "channel_uid": channel_data.get("channel_id"),
        "name": channel_data.get("channel_name"),
        "description": channel_data.get("description", ""),
        "subscribers": channel_data.get("subscriber_count", 0),
        "total_views": channel_data.get("view_count", 0),
        "total_videos": channel_data.get("video_count", 0),
        "created_at": convert_to_mysql_datetime(channel_data.get("published_at")),
        "thumbnail_url": channel_data.get("thumbnail_url", "")
    }

    existing_channel = session.query(Channel).filter_by(
        channel_uid=channel_dict["channel_uid"]
    ).first()

    if existing_channel:
        # UPDATE (Upsert)
        existing_channel.name = channel_dict["name"]
        existing_channel.description = channel_dict["description"]
        existing_channel.subscribers = channel_dict["subscribers"]
        existing_channel.total_views = channel_dict["total_views"]
        existing_channel.total_videos = channel_dict["total_videos"]
        existing_channel.created_at = channel_dict["created_at"]
        existing_channel.thumbnail_url = channel_dict["thumbnail_url"]
    else:
        # INSERT
        new_channel = Channel(**channel_dict)
        session.add(new_channel)

    session.commit()
    session.close()


# -----------------------------
# Insert or Update Video
# -----------------------------
def insert_or_update_video(video_data):
    session = get_session()

    # Map keys from video_extractor to database columns
    video_dict = {
        "video_id": video_data.get("video_id"),
        "channel_uid": video_data.get("channel_id"),  # Need to pass this from caller
        "title": video_data.get("title", ""),
        "published_at": convert_to_mysql_datetime(video_data.get("published_at")),
        "duration": video_data.get("duration", 0),
        "view_count": video_data.get("view_count", 0),
        "like_count": video_data.get("like_count", 0),
        "comment_count": video_data.get("comment_count", 0)
    }

    existing_video = session.query(Video).filter_by(
        video_id=video_dict["video_id"]
    ).first()

    if existing_video:
        # UPDATE video statistics
        existing_video.title = video_dict["title"]
        existing_video.published_at = video_dict["published_at"]
        existing_video.duration = video_dict["duration"]
        existing_video.view_count = video_dict["view_count"]
        existing_video.like_count = video_dict["like_count"]
        existing_video.comment_count = video_dict["comment_count"]
    else:
        # INSERT
        new_video = Video(**video_dict)
        session.add(new_video)

    session.commit()
    session.close()


# -----------------------------
# Store Complete Channel Data
# -----------------------------
def store_channel_data(channel_data, videos_list):

    # 1️⃣ Insert / Update Channel
    insert_or_update_channel(channel_data)

    # 2️⃣ Insert / Update Videos
    channel_id = channel_data.get("channel_id")
    for video in videos_list:
        video["channel_id"] = channel_id  # Add channel_id to each video
        insert_or_update_video(video)

    return {
        "channel_name": channel_data.get("channel_name"),
        "videos_processed": len(videos_list)
    }
