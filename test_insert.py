from data_processing.data_insertion import store_channel_data
from datetime import datetime

channel_data = {
    "channel_uid": "TEST123",
    "name": "Test Channel",
    "description": "Sample",
    "subscribers": 1000,
    "total_views": 50000,
    "total_videos": 1,
    "created_at": datetime.now(),
    "thumbnail_url": "http://test.com/image.jpg",
}

videos_list = [
    {
        "video_id": "VID001",
        "channel_uid": "TEST123",
        "title": "Video 1",
        "published_at": datetime.now(),
        "duration": 600,
        "views": 1000,
        "likes": 200,
        "comments": 50,
    }
]

summary = store_channel_data(channel_data, videos_list)
print(summary)
