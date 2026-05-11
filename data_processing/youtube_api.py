import os
import pandas as pd
from googleapiclient.discovery import build
from dotenv import load_dotenv
from utils.error_handler import safe_api_call, logger, friendly_error

load_dotenv()
API_KEY = os.getenv("YOUTUBE_API_KEY")


def get_youtube_service():
    def _get():
        if not API_KEY:
            raise ValueError("YOUTUBE_API_KEY not found in .env")
        return build("youtube", "v3", developerKey=API_KEY)

    return safe_api_call(
        _get, error_msg="YouTube API connection failed. Check .env API key."
    )


def get_channel_data(channel_id):
    if not channel_id:
        return None
    youtube = get_youtube_service()
    if not youtube:
        return None
    try:
        request = youtube.channels().list(part="snippet,statistics", id=channel_id)
        response = request.execute()
        items = response.get("items", [])
        if not items:
            logger.warning(f"No data for channel {channel_id}")
            return pd.DataFrame()
        item = items[0]
        data = {
            "channel_uid": channel_id,
            "name": item["snippet"]["title"],
            "description": item["snippet"]["description"],
            "subscribers": int(item["statistics"].get("subscriberCount", 0)),
            "total_views": int(item["statistics"].get("viewCount", 0)),
            "total_videos": int(item["statistics"].get("videoCount", 0)),
            "created_at": item["snippet"]["publishedAt"],
        }
        return pd.DataFrame([data])
    except Exception as e:
        logger.error(f"Channel data error {channel_id}: {e}")
        return pd.DataFrame()


def get_multiple_channels_data(channel_ids):
    dfs = []
    for cid in channel_ids:
        df = get_channel_data(cid)
        if not df.empty:
            dfs.append(df)
    if dfs:
        return pd.concat(dfs, ignore_index=True)
    return pd.DataFrame()


def get_channel_details(channel_id):
    youtube = get_youtube_service()
    if not youtube:
        return None
    try:
        request = youtube.channels().list(part="snippet,statistics", id=channel_id)
        response = request.execute()
        return response.get("items", [{}])[0]
    except Exception as e:
        logger.error(f"Channel details error {channel_id}: {e}")
        return {}


def extract_channel_data(channel_id):
    item = get_channel_details(channel_id)
    if not item:
        return pd.DataFrame()
    data = {
        "channel_uid": channel_id,
        "name": item.get("snippet", {}).get("title", ""),
        "description": item.get("snippet", {}).get("description", ""),
        "subscribers": int(item.get("statistics", {}).get("subscriberCount", 0)),
        "total_video_views": int(item.get("statistics", {}).get("viewCount", 0)),
        "total_videos": int(item.get("statistics", {}).get("videoCount", 0)),
        "created_at": item.get("snippet", {}).get("publishedAt"),
        "thumbnail_url": item.get("snippet", {})
        .get("thumbnails", {})
        .get("default", {})
        .get("url", ""),
    }
    return pd.DataFrame([data])
