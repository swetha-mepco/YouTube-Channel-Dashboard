import sys
import os
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from data_processing.youtube_api import get_channel_details

st.set_page_config(page_title="YouTube Analytics Dashboard")
st.title("📊 YouTube Analytics Dashboard")
st.write("Hello World! Streamlit is working 🚀")


    