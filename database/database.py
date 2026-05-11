import sqlite3


class YouTubeDBHandler:
    def __init__(self, db_name="youtube_data.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()

    # -----------------------------------
    # Create Tables
    # -----------------------------------
    def create_tables(self):
        # Channels Table
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS channels (
                channel_id TEXT PRIMARY KEY,
                channel_name TEXT,
                description TEXT,
                published_at TEXT,
                subscriber_count INTEGER,
                view_count INTEGER,
                video_count INTEGER
            )
        """
        )

        # Videos Table
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS videos (P
                video_id TEXT PRIMARY KEY,
                channel_id TEXT,
                title TEXT,
                description TEXT,
                published_at TEXT,
                view_count INTEGER,
                like_count INTEGER,
                comment_count INTEGER,
                FOREIGN KEY (channel_id) REFERENCES channels(channel_id)
            )
        """
        )

        self.conn.commit()

    # -----------------------------------
    # Insert Channel & Video Data
    # -----------------------------------
    def process_channel_data(self, channel_data, videos_list):
        # Insert channel safely
        self.cursor.execute(
            """
            INSERT OR REPLACE INTO channels 
            (channel_id, channel_name, description, published_at, subscriber_count, view_count, video_count)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            (
                channel_data.get("channel_id"),
                channel_data.get("channel_name"),
                channel_data.get("description", ""),
                channel_data.get("published_at", ""),
                channel_data.get("subscriber_count", 0),
                channel_data.get("view_count", 0),
                channel_data.get("video_count", 0),
            ),
        )

        # Insert videos safely
        for video in videos_list:
            video_id = video.get("video_id") or video.get("id") or video.get("videoId")

            if video_id is None:
                continue  # skip invalid video

            self.cursor.execute(
                """
                INSERT OR REPLACE INTO videos
                (video_id, channel_id, title, description, published_at, view_count, like_count, comment_count)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    video_id,
                    channel_data.get("channel_id"),
                    video.get("title", ""),
                    video.get("description", ""),
                    video.get("published_at", ""),
                    video.get("view_count", 0),
                    video.get("like_count", 0),
                    video.get("comment_count", 0),
                ),
            )

        self.conn.commit()

    # -----------------------------------
    # Close DB
    # -----------------------------------
    def close(self):
        self.conn.close()
