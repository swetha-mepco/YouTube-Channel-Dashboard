from database.db import engine
from sqlalchemy import text


def create_performance_indexes():
    """
    Create database indexes for optimal query performance. Safe to run multiple times.
    """
    indexes = [
        # Videos table - most queried columns
        "CREATE INDEX IF NOT EXISTS idx_videos_channel_uid ON videos(channel_uid)",
        "CREATE INDEX IF NOT EXISTS idx_videos_published_at ON videos(published_at)",
        "CREATE INDEX IF NOT EXISTS idx_videos_view_count ON videos(view_count)",
        "CREATE INDEX IF NOT EXISTS idx_videos_like_comment ON videos(like_count, comment_count)",
        # Channels table
        "CREATE INDEX IF NOT EXISTS idx_channels_uid ON channels(channel_uid)",
        "CREATE INDEX IF NOT EXISTS idx_channels_subscribers ON channels(subscribers)",
        # Composite for common joins/filters
        "CREATE INDEX IF NOT EXISTS idx_videos_channel_published ON videos(channel_uid, published_at)",
        "CREATE INDEX IF NOT EXISTS idx_videos_channel_view ON videos(channel_uid, view_count)",
    ]

    with engine.connect() as conn:
        for idx_sql in indexes:
            try:
                conn.execute(text(idx_sql))
                print(f"✅ {idx_sql.split('ON')[0].strip()}")
            except Exception as e:
                print(f"⚠ {e}")
        conn.commit()
    print("🏎️ Performance indexes applied!")


if __name__ == "__main__":
    create_performance_indexes()
