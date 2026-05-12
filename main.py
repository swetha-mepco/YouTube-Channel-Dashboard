import streamlit as st

# ============================================================
# Global Config
# ============================================================
st.set_page_config(
    page_title="YouTube Pro Hub",
    page_icon="📊",
    layout="wide"
)

# ============================================================
# Import Pages
# ============================================================
from modules import app_task11

# ============================================================
# Sidebar Navigation
# ============================================================
st.sidebar.title("📂 Navigation")

page = st.sidebar.radio(
    "Go To",
    [
        "🏠 Home",
        "📊 Dashboard",
        "🔍 Analyse Channels",
        "🎬 Videos",
    ]
)

# ============================================================
# Home Page
# ============================================================
if page == "🏠 Home":

    st.title("📊 YouTube Pro Hub")

    st.markdown("---")

    st.subheader("Welcome to YouTube Analytics Dashboard")

    st.write(
        """
        Use the sidebar to navigate through different modules.

        Available Modules:
        - 📊 Dashboard
        - 🔍 Analyse Channels
        - 🎬 Videos
        """
    )

# ============================================================
# Dashboard
# ============================================================
elif page == "📊 Dashboard":

    app_task11.display_dashboard()

# ============================================================
# Analyse Channels
# ============================================================
elif page == "🔍 Analyse Channels":

    st.title("🔍 Analyse Channels")

    st.write("Load Task 10 here...")

# ============================================================
# Videos
# ============================================================
elif page == "🎬 Videos":

    st.title("🎬 Videos")

    st.write("Load Task 12 here...")