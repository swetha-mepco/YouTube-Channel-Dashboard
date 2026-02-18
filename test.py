from data_processing.youtube_api import get_multiple_channels_data

channel_list = [
    "UC_x5XG1OV2P6uZZ5FSM9Ttw",  # Google Developers
    "UC29ju8bIPH5as8OGnQzwJyA"   # Traversy Media
]

df = get_multiple_channels_data(channel_list)
print(df)
