from data_processing.video_extractor import extract_channel_videos

channel_id = "UC295-Dw_tDNtZXFeAPAW6Aw"
df = extract_channel_videos(channel_id)
print(f"Total videos: {len(df)}")
print(df.head())
