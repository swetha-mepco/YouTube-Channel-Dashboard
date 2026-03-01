"""
Main Streamlit Application
==========================
This is the main entry point for the YouTube Analytics Dashboard.
Use this to navigate between different tasks.
"""

import streamlit as st

# ============================================================
# Page Configuration
# ============================================================
st.set_page_config(
    page_title="YouTube Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)


# ============================================================
# Sidebar - Task Navigation
# ============================================================
st.sidebar.title("📊 YouTube Dashboard")
st.sidebar.markdown("---")

# Task selection
task_options = [
    "🏠 Home",
    "📥 Task 8: Data Collection",
    "📊 Task 9: Analytics Queries",
    "📈 Task 11: Channel Overview",
    "📉 Task 12: Visualizations Part 1",
    "📊 Task 13: Visualizations Part 2"
]

selected_task = st.sidebar.radio("Select a page:", task_options)


# ============================================================
# Home Page
# ============================================================
if selected_task == "🏠 Home":
    st.title("📊 YouTube Analytics Dashboard")
    st.markdown("---")
    
    st.markdown("""
    ## 🎯 Welcome to YouTube Analytics Dashboard!
    
    This dashboard helps you analyze YouTube channel performance and engagement metrics.
    
    ### 📋 Available Tasks:
    
    | Task | Description |
    |------|-------------|
    | **Task 8** | Data Collection - Fetch and store YouTube channel data |
    | **Task 9** | Analytics Queries - SQL queries for insights |
    | **Task 11** | Channel Overview - Interactive dashboard with metrics |
    | **Task 12** | Visualizations Part 1 - Line, Bar, Pie, Scatter charts |
    | **Task 13** | Visualizations Part 2 - Heatmap, Histogram, Funnel charts |
    
    ### 🚀 Getting Started:
    
    1. **First**, go to **Task 8** to fetch and store channel data
    2. **Then**, explore analytics with **Task 9**
    3. **View** the interactive dashboard in **Task 11**
    4. **Explore** visualizations in **Task 12** and **Task 13**
    
    ### ⚠️ Prerequisites:
    
    - Make sure MySQL is running
    - YouTube API key is configured in `.env` file
    - Run: `pip install streamlit plotly pandas sqlalchemy pymysql`
    
    ---
    
    ### 📝 To Run Specific Tasks:
    
    
```
bash
    # Task 8 - Data Collection
    streamlit run app/app_task8.py
    
    # Task 9 - Analytics Queries  
    streamlit run app/app_task9.py
    
    # Task 11 - Channel Overview
    streamlit run app/app_task11.py
    
    # Task 12 - Visualizations Part 1
    streamlit run app/app_task12.py
    
    # Task 13 - Visualizations Part 2
    streamlit run app/app_task13.py
    
```
    """)
    
    st.info("👈 Select a task from the sidebar to get started!")


# ============================================================
# Task 8: Data Collection
# ============================================================
elif selected_task == "📥 Task 8: Data Collection":
    st.switch_page("app/app_task8.py")


# ============================================================
# Task 9: Analytics Queries
# ============================================================
elif selected_task == "📊 Task 9: Analytics Queries":
    st.switch_page("app/app_task9.py")


# ============================================================
# Task 11: Channel Overview
# ============================================================
elif selected_task == "📈 Task 11: Channel Overview":
    st.switch_page("app/app_task11.py")


# ============================================================
# Task 12: Visualizations Part 1
# ============================================================
elif selected_task == "📉 Task 12: Visualizations Part 1":
    st.switch_page("app/app_task12.py")


# ============================================================
# Task 13: Visualizations Part 2
# ============================================================
elif selected_task == "📊 Task 13: Visualizations Part 2":
    st.switch_page("app/app_task13.py")


# ============================================================
# Footer
# ============================================================
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        <p>📊 YouTube Analytics Dashboard | Milestone 2</p>
    </div>
    """,
    unsafe_allow_html=True
)
