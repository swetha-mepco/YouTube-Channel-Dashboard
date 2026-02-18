import os
import pandas as pd
from googleapiclient.discovery import build
from dotenv import load_dotenv

# Load API key from .env file
load_dotenv()
API_KEY = os.getenv("YOUTUBE_API_KEY")


def get_youtube_service():
    try:
        youtube = build('youtube', 'v3', developerKey=API_KEY)
        return youtube
    except Exception as e:
        print("❌ Error connecting to YouTube API:", e)
        return None


def get_channel_data(channel_id):
    try:
        youtube = get_youtube_service()
        if youtube is None:
            return None

        request = youtube.channels().list(
            part="snippet,statistics",
            id=channel_id
        )
        response = request.execute()

        # Safely check if response is a dict and contains items
        if not isinstance(response, dict):
            print(f"⚠ Warning: API returned unexpected response for Channel ID: {channel_id}")
            return None

        items = response.get("items", [])
        if not items:
            print(f"⚠ Warning: No data found for Channel ID: {channel_id}")
            return None

        item = items[0]

        # Extract data safely
        data = {
            "channel_id": channel_id,
            "channel_name": item["snippet"]["title"],
            "description": item["snippet"]["description"],
            "subscribers": int(item["statistics"].get("subscriberCount", 0)),
            "total_views": int(item["statistics"].get("viewCount", 0)),
            "total_videos": int(item["statistics"].get("videoCount", 0)),
            "created_at": item["snippet"]["publishedAt"]
        }

        return pd.DataFrame([data])

    except Exception as e:
        print(f"❌ Error fetching channel {channel_id}: {e}")
        return None


def get_multiple_channels_data(channel_ids):
    """
    Fetch channel data for a list of channel IDs.
    Returns a combined pandas DataFrame.
    """
    all_data = []

    for cid in channel_ids:
        df = get_channel_data(cid)
        if df is not None:
            all_data.append(df)
        else:
            print(f"⚠ Warning: Channel ID {cid} is invalid or data not found.")

    if all_data:
        combined_df = pd.concat(all_data, ignore_index=True)
        return combined_df
    else:
        print("❌ No valid channel data found.")
        return pd.DataFrame()  # empty DataFrame

def get_channel_details(channel_id):
    youtube = get_youtube_service()
    if youtube is None:
        return None

    try:
        request = youtube.channels().list(
            part="snippet,statistics",
            id=channel_id
        )
        response = request.execute()
        items = response.get("items", [])
        if not items:
            print(f"⚠ No data found for channel ID: {channel_id}")
            return None
        return items[0]  # return first channel dict
    except Exception as e:
        print(f"❌ Error fetching channel {channel_id}: {e}")
        return None

# 3️⃣ Extract channel data as pandas DataFrame
def extract_channel_data(channel_id):
    item = get_channel_details(channel_id)
    if item is None:
        return None

    data = {
        "channel_id": channel_id,
        "channel_name": item["snippet"]["title"],
        "description": item["snippet"]["description"],
        "subscriber_count": int(item["statistics"].get("subscriberCount", 0)),
        "video_count": int(item["statistics"].get("videoCount", 0)),
        "view_count": int(item["statistics"].get("viewCount", 0)),
        "created_at": item["snippet"]["publishedAt"],
        "thumbnail": item["snippet"]["thumbnails"]["default"]["url"]
    }

    return pd.DataFrame([data])