import sqlite3

conn = sqlite3.connect("youtube_analytics.db")
cursor = conn.cursor()

cursor.execute(
    """
CREATE TABLE IF NOT EXISTS channels (
    channel_id TEXT PRIMARY KEY,
    channel_name TEXT,
    description TEXT,
    subscribers INTEGER,
    total_views INTEGER,
    total_videos INTEGER,
    created_at TEXT
)
"""
)

cursor.execute(
    """
CREATE TABLE IF NOT EXISTS videos (
    video_id TEXT PRIMARY KEY,
    channel_id TEXT,
    title TEXT,
    description TEXT,
    published_at TEXT,
    duration TEXT,
    FOREIGN KEY(channel_id) REFERENCES channels(channel_id)
)
"""
)

cursor.execute(
    """
CREATE TABLE IF NOT EXISTS video_statistics (
    video_id TEXT PRIMARY KEY,
    views INTEGER,
    likes INTEGER,
    comments INTEGER,
    FOREIGN KEY(video_id) REFERENCES videos(video_id)
)
"""
)

conn.commit()
conn.close()

print("Tables created successfully!")
