# test_analytics.py
from analytics_queries import (
    top_10_most_viewed,
    avg_video_duration_per_channel,
    engagement_rate,
    top_videos_by_engagement,
    posting_frequency,
    monthly_upload_trends,
)

print("✅ Top 10 Most Viewed Videos")
print(top_10_most_viewed(), "\n")

print("✅ Average Video Duration Per Channel")
print(avg_video_duration_per_channel(), "\n")

print("✅ Engagement Rate per Video")
print(engagement_rate(), "\n")

print("✅ Top Videos by Engagement")
print(top_videos_by_engagement(), "\n")

print("✅ Posting Frequency Analysis")
print(posting_frequency(), "\n")

print("✅ Monthly Upload Trends")
print(monthly_upload_trends(), "\n")
