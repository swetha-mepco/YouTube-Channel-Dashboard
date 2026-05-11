from database.database import insert_or_update_channel

sample_channel = {
    "channel_id": "UC123",
    "channel_name": "Tech Channel",
    "description": "Technology videos",
    "subscribers": 10000,
    "total_views": 500000,
    "total_videos": 50,
    "created_at": "2020-01-01",
}

insert_or_update_channel(sample_channel)
