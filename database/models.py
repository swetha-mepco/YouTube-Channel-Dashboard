# database/models.py

from sqlalchemy import Column, String, Integer, BigInteger, Text, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


# Channel Table
class Channel(Base):
    __tablename__ = "channels"

    id = Column(Integer, primary_key=True, autoincrement=True)
    channel_uid = Column(String(100), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    subscribers = Column(BigInteger)
    total_views = Column(BigInteger)
    total_videos = Column(Integer)
    created_at = Column(DateTime)
    thumbnail_url = Column(String(255))

    # Relationship to videos
    videos = relationship(
        "Video", back_populates="channel", cascade="all, delete-orphan"
    )


# Video Table


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    video_id = Column(String(255), unique=True, nullable=False)
    channel_uid = Column(
        String(100), ForeignKey("channels.channel_uid"), nullable=False
    )
    title = Column(String(255))
    published_at = Column(DateTime)
    duration = Column(Integer)
    view_count = Column(BigInteger, default=0)
    like_count = Column(BigInteger, default=0)
    comment_count = Column(BigInteger, default=0)

    # Relationship to Channel
    channel = relationship("Channel", back_populates="videos")
