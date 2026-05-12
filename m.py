import streamlit as st

# ============================================================
# Import Modules
# ============================================================
from modules import (
    app_task10,
    app_task11,
    app_task12,
    app_task13,
    app_task16,
    app_task17
)

# Future Tasks
# from modules import app_task13_comparison
# from modules import app_task13_insights
# from modules import app_task16
# from modules import app_task17


# ============================================================
# Page Configuration
# ============================================================
st.set_page_config(
    page_title="YouTube Channel Performance and Engagement Analytics Dashboard",
    page_icon="📺",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# Sidebar Navigation
# ============================================================
st.sidebar.title("📂 Navigation")

selection = st.sidebar.radio(
    "Go To",
    [
        "🏠 Home",
        "📊 Dashboard",
        "🔍 Analyse Channels",
        "🎬 Videos",
        "⚖️ Comparison",
        "📈 Channel Insights",
        "📤 Reports & Exports",
        "❓ Help & FAQ",
    ],
)


# ============================================================
# HOME PAGE
# ============================================================
if selection == "🏠 Home":

    st.title("📺 YouTube Channel Performance and Engagement Analytics Dashboard ")

    st.markdown("---")

    st.subheader("🚀 Welcome to YouTube Analytics Dashboard")

    st.write(
        """
        This platform helps you analyse YouTube channels,
        videos, engagement metrics, trends, and performance insights.
        """
    )


    st.markdown("---")

    st.success("✅ Select any module from the sidebar to continue.")


# ============================================================
# TASK 11 - DASHBOARD
# ============================================================
elif selection == "📊 Dashboard":

    app_task11.run()


# ============================================================
# TASK 10 - ANALYSE CHANNELS
# ============================================================
elif selection == "🔍 Analyse Channels":

    app_task10.run()


# ============================================================
# TASK 12 - VIDEOS
# ============================================================
elif selection == "🎬 Videos":

    app_task12.run()


# ============================================================
# TASK 13 - COMPARISON
# ============================================================
elif selection == "⚖️ Comparison":

    st.title("⚖️ Channel Comparison")

    app_task13.run()


# ============================================================
# TASK 13 - CHANNEL INSIGHTS
# ============================================================
elif selection == "📈 Channel Insights":

    st.title("📈 Channel Insights")

    app_task13.run()


# ============================================================
# TASK 16 - REPORTS & EXPORTS
# ============================================================
elif selection == "📤 Reports & Exports":

    st.title("📤 Reports & Exports")

    app_task16.run()


# ============================================================
# TASK 17 - HELP & FAQ
# ============================================================
elif selection == "❓ Help & FAQ":

    st.title("❓ Help & FAQ")
    app_task17.run()
    st.markdown("---")

    st.subheader("Frequently Asked Questions")

    with st.expander("How to use the dashboard?"):
        st.write(
            """
            Select a module from the sidebar navigation.
            Each module provides different analytics features.
            """
        )

    with st.expander("How to analyse channels?"):
        st.write(
            """
            Open the Analyse Channels page and select
            a channel from the dropdown menu.
            """
        )

    with st.expander("How to compare channels?"):
        st.write(
            """
            Open the Dashboard module and enable
            Channel Comparison from the sidebar.
            """
        )

    st.success("✅ Need more help? Contact the project developer.")