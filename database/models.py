from sqlalchemy import Column, Integer, String, ForeignKey, BigInteger
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Channel(Base):
    __tablename__ = "channels"

    id = Column(Integer, primary_key=True)
    channel_uid = Column(String(100), unique=True)
    name = Column(String(255))

    videos = relationship("Video", back_populates="channel")


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True)
    video_uid = Column(String(100), unique=True)
    channel_id = Column(Integer, ForeignKey("channels.id"))
    title = Column(String(255))

    channel = relationship("Channel", back_populates="videos")
    statistics = relationship("VideoStatistics", back_populates="video")


class VideoStatistics(Base):
    __tablename__ = "video_statistics"

    id = Column(Integer, primary_key=True)
    video_id = Column(Integer, ForeignKey("videos.id"))
    view_count = Column(BigInteger)
    like_count = Column(BigInteger)
    comment_count = Column(BigInteger)

    video = relationship("Video", back_populates="statistics")
