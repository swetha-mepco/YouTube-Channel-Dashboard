import sqlite3


def create_connection():
    conn = sqlite3.connect("youtube_analytics.db")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def create_tables():
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS channels (
        channel_id TEXT PRIMARY KEY,
        channel_name TEXT NOT NULL,
        description TEXT,
        subscribers INTEGER,
        total_views INTEGER,
        total_videos INTEGER,
        created_at TEXT
    );
    """
    )

    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS videos (
        video_id TEXT PRIMARY KEY,
        channel_id TEXT,
        title TEXT NOT NULL,
        description TEXT,
        published_at TEXT,
        duration TEXT,
        FOREIGN KEY (channel_id) REFERENCES channels(channel_id)
            ON DELETE CASCADE
    );
    """
    )

    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS video_statistics (
        video_id TEXT PRIMARY KEY,
        views INTEGER,
        likes INTEGER,
        comments INTEGER,
        FOREIGN KEY (video_id) REFERENCES videos(video_id)
            ON DELETE CASCADE
    );
    """
    )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    print("✅ Tables created successfully!")
