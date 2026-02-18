import os
import pandas as pd
from googleapiclient.discovery import build
from dotenv import load_dotenv

# Load API key
load_dotenv()
API_KEY = os.getenv("YOUTUBE_API_KEY")

# Create YouTube API service
def get_youtube_service():
    try:
        youtube = build('youtube', 'v3', developerKey=API_KEY)
        return youtube
    except Exception as e:
        print("❌ Error connecting to YouTube API:", e)
        return None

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
                pageToken=next_page_token
            )
            response = request.execute()

            for item in response.get("items", []):
                if item["id"]["kind"] == "youtube#video":
                    video_ids.append(item["id"]["videoId"])

            next_page_token = response.get("nextPageToken")
            if not next_page_token:
                break

        except Exception as e:
            print(f"❌ Error fetching video IDs: {e}")
            break

    return video_ids


def get_video_details(video_ids):
    youtube = get_youtube_service()
    if youtube is None:
        return pd.DataFrame()

    all_data = []

    for i in range(0, len(video_ids), 50):
        batch_ids = video_ids[i:i+50]
        try:
            request = youtube.videos().list(
                part="snippet,statistics,contentDetails",
                id=",".join(batch_ids)
            )
            response = request.execute()

            for item in response.get("items", []):
                thumbnail_url = ""
                try:
                    thumbnail_url = item["snippet"]["thumbnails"]["default"]["url"]
                except KeyError:
                    thumbnail_url = ""
                data = {
                    #"video_id": item["id"],
                    "video_id": item.get("id", ""),
                    "title": item["snippet"]["title"],
                    "description": item["snippet"]["description"],
                    "published_at": item["snippet"]["publishedAt"],
                    "duration": item["contentDetails"]["duration"],
                    "view_count": int(item["statistics"].get("viewCount", 0)),
                    "like_count": int(item["statistics"].get("likeCount", 0)),
                    "comment_count": int(item["statistics"].get("commentCount", 0)),
                    #"thumbnail": item["snippet"]["thumbnails"]["default"]["url"]
                     "thumbnail": thumbnail_url
                }
                all_data.append(data)

        except Exception as e:
            print(f"❌ Error fetching video details: {e}")
            continue

    df = pd.DataFrame(all_data)
    return df


def extract_channel_videos(channel_id):
    print("Fetching all video IDs...")
    video_ids = get_all_video_ids(channel_id)

    if not video_ids:
        print("❌ No videos found for this channel.")
        return pd.DataFrame()

    print(f"Found {len(video_ids)} videos. Fetching details...")
    df = get_video_details(video_ids)

    # Handle missing values
    df.fillna({
        "view_count": 0,
        "like_count": 0,
        "comment_count": 0,
        "description": ""
    }, inplace=True)

    return df
