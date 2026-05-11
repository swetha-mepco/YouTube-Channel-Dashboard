import os
import pandas as pd
from googleapiclient.discovery import build
from dotenv import load_dotenv
from utils.error_handler import logger
import streamlit as st  # for st.error if needed

# --------------------------------------------------
# Load API Key
# --------------------------------------------------
load_dotenv()
API_KEY = os.getenv("YOUTUBE_API_KEY")


# --------------------------------------------------
# Create YouTube Service
# --------------------------------------------------
def get_youtube_service():
    try:
        return build("youtube", "v3", developerKey=API_KEY)
    except Exception as e:
        logger.error(f"Error connecting to YouTube API: {e}")
        return None


# --------------------------------------------------
# Get Channel Information
# --------------------------------------------------
def get_channel_info(channel_id):
    youtube = get_youtube_service()
    if youtube is None:
        return None

    try:
        request = youtube.channels().list(part="snippet,statistics", id=channel_id)
        response = request.execute()

        if not response.get("items"):
            return None

        channel = response["items"][0]

        return {
            "channel_id": channel_id,
            "channel_name": channel["snippet"]["title"],
            "description": channel["snippet"]["description"],
            "published_at": channel["snippet"]["publishedAt"],
            "subscriber_count": int(channel["statistics"].get("subscriberCount", 0)),
            "view_count": int(channel["statistics"].get("viewCount", 0)),
            "video_count": int(channel["statistics"].get("videoCount", 0)),
        }

    except Exception as e:
        logger.error(f"Error fetching channel info: {e}")
        return None


# --------------------------------------------------
# Get All Video IDs
# --------------------------------------------------
def get_all_video_ids(channel_id):
    youtube = get_youtube_service()
    if youtube is None:
        return []

    video_ids = []
    next_page_token = None

    while True:
        try:
            request = youtube.search().list(
                part="id",
                channelId=channel_id,
                maxResults=50,
                order="date",
                pageToken=next_page_token,
                type="video",
            )
            response = request.execute()

            for item in response.get("items", []):
                video_ids.append(item["id"]["videoId"])

            next_page_token = response.get("nextPageToken")
            if not next_page_token:
                break

        except Exception as e:
            logger.error(f"Error fetching video IDs: {e}")
            break

    return video_ids


# --------------------------------------------------
# Get Video Details
# --------------------------------------------------
def get_video_details(video_ids):
    youtube = get_youtube_service()
    if youtube is None:
        return []

    videos_list = []

    for i in range(0, len(video_ids), 50):
        batch_ids = video_ids[i : i + 50]

        try:
            request = youtube.videos().list(
                part="snippet,statistics,contentDetails", id=",".join(batch_ids)
            )
            response = request.execute()

            for item in response.get("items", []):
                # Parse duration from ISO 8601 format
                duration_str = item.get("contentDetails", {}).get("duration", "PT0S")
                duration_seconds = parse_duration(duration_str)

                videos_list.append(
                    {
                        "video_id": item.get("id", ""),
                        "title": item["snippet"]["title"],
                        "description": item["snippet"]["description"],
                        "published_at": item["snippet"]["publishedAt"],
                        "thumbnail": item["snippet"]["thumbnails"]["high"]["url"]
                        if "thumbnails" in item["snippet"]
                        else "",
                        "view_count": int(item["statistics"].get("viewCount", 0)),
                        "like_count": int(item["statistics"].get("likeCount", 0)),
                        "comment_count": int(item["statistics"].get("commentCount", 0)),
                        "duration": duration_seconds,
                    }
                )

        except Exception as e:
            logger.error(f"Error fetching video details: {e}")
            continue

    return videos_list


# --------------------------------------------------
# Helper: Parse ISO 8601 Duration to Seconds
# --------------------------------------------------
def parse_duration(duration_str):
    """
    Convert ISO 8601 duration (e.g., 'PT1H30M45S') to seconds.
    """
    import re

    if not duration_str:
        return 0

    # Parse PT1H30M45S format
    hours = 0
    minutes = 0
    seconds = 0

    hour_match = re.search(r"(\d+)H", duration_str)
    min_match = re.search(r"(\d+)M", duration_str)
    sec_match = re.search(r"(\d+)S", duration_str)

    if hour_match:
        hours = int(hour_match.group(1))
    if min_match:
        minutes = int(min_match.group(1))
    if sec_match:
        seconds = int(sec_match.group(1))

    return hours * 3600 + minutes * 60 + seconds


# --------------------------------------------------
# Extract Channel Videos (Returns DataFrame)
# --------------------------------------------------
def extract_channel_videos(channel_id):
    """
    Complete workflow:
    1) Fetch all video IDs for the channel
    2) Fetch video details
    3) Return as DataFrame
    """
    video_ids = get_all_video_ids(channel_id)

    if not video_ids:
        return pd.DataFrame()

    videos_list = get_video_details(video_ids)

    if not videos_list:
        return pd.DataFrame()

    # Convert to DataFrame
    df = pd.DataFrame(videos_list)

    # Convert duration seconds to readable format
    df["duration"] = df["duration"].apply(format_duration)

    return df


# --------------------------------------------------
# Helper: Format Duration
# --------------------------------------------------
def format_duration(seconds):
    """
    Convert seconds to HH:MM:SS format.
    """
    if seconds == 0:
        return "0:00"

    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60

    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes}:{secs:02d}"


# --------------------------------------------------
# TASK 8 MAIN FUNCTION
# --------------------------------------------------
def extract_channel_data(channel_id):
    """
    Complete workflow:
    1) Fetch channel info
    2) Fetch all video IDs
    3) Fetch video details
    4) Return channel_data and videos_list
    """

    # Step 1: Channel Info
    channel_data = get_channel_info(channel_id)
    if channel_data is None:
        return None, []

    # Step 2: Video IDs
    video_ids = get_all_video_ids(channel_id)

    # Step 3: Video Details
    videos_list = get_video_details(video_ids)

    return channel_data, videos_list
