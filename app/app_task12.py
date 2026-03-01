"""
Task 12: Data Visualization - Charts and Graphs (Part 1)
=======================================================
This module creates interactive visualizations using Plotly:
1. Line Chart - Views over time
2. Bar Chart - Top 10 most viewed videos
3. Pie Chart - Video distribution by year/month
4. Scatter Plot - Views vs engagement relationship
"""

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from database.db import get_session
from sqlalchemy import text


# ============================================================
# Page Configuration
# ============================================================
st.set_page_config(
    page_title="YouTube Dashboard - Visualizations",
    page_icon="📈",
    layout="wide"
)


# ============================================================
# Helper Functions
# ============================================================
def get_all_videos():
    """Get all videos with channel information."""
    session = get_session()
    query = text("""
        SELECT 
            v.title,
            v.channel_uid,
            c.name as channel_name,
            v.view_count,
            v.like_count,
            v.comment_count,
            v.published_at,
            v.duration
        FROM videos v
        LEFT JOIN channels c ON v.channel_uid = c.channel_uid
        ORDER BY v.published_at DESC
    """)
    result = session.execute(query).fetchall()
    session.close()
    
    df = pd.DataFrame(result, columns=[
        "title", "channel_uid", "channel_name", "view_count", 
        "like_count", "comment_count", "published_at", "duration"
    ])
    
    if not df.empty:
        df['published_at'] = pd.to_datetime(df['published_at'])
        # Calculate engagement rate
        df['engagement_rate'] = ((df['like_count'] + df['comment_count']) / df['view_count'] * 100).fillna(0)
        # Extract date components
        df['year'] = df['published_at'].dt.year
        df['month'] = df['published_at'].dt.month
        df['month_name'] = df['published_at'].dt.month_name()
        df['date'] = df['published_at'].dt.date
    
    return df


def get_channel_videos(channel_uid):
    """Get videos for a specific channel."""
    session = get_session()
    query = text("""
        SELECT 
            v.title,
            v.channel_uid,
            c.name as channel_name,
            v.view_count,
            v.like_count,
            v.comment_count,
            v.published_at,
            v.duration
        FROM videos v
        LEFT JOIN channels c ON v.channel_uid = c.channel_uid
        WHERE v.channel_uid = :channel_uid
        ORDER BY v.published_at DESC
    """)
    result = session.execute(query, {"channel_uid": channel_uid}).fetchall()
    session.close()
    
    df = pd.DataFrame(result, columns=[
        "title", "channel_uid", "channel_name", "view_count", 
        "like_count", "comment_count", "published_at", "duration"
    ])
    
    if not df.empty:
        df['published_at'] = pd.to_datetime(df['published_at'])
        df['engagement_rate'] = ((df['like_count'] + df['comment_count']) / df['view_count'] * 100).fillna(0)
        df['year'] = df['published_at'].dt.year
        df['month'] = df['published_at'].dt.month
        df['month_name'] = df['published_at'].dt.month_name()
        df['date'] = df['published_at'].dt.date
    
    return df


def get_all_channels():
    """Get all channels from database."""
    session = get_session()
    query = text("""
        SELECT channel_uid, name
        FROM channels
        ORDER BY name
    """)
    result = session.execute(query).fetchall()
    session.close()
    
    return pd.DataFrame(result, columns=["channel_uid", "name"])


# ============================================================
# Sidebar - Filter Options
# ============================================================
st.sidebar.title("🎛️ Filters")

# Get channels
channels_df = get_all_channels()

# Channel selection
channel_options = ["All Channels"] + channels_df["name"].tolist()
selected_view = st.sidebar.selectbox("Select Channel View", channel_options)

if selected_view == "All Channels":
    df = get_all_videos()
else:
    channel_uid = channels_df[channels_df["name"] == selected_view]["channel_uid"].values[0]
    df = get_channel_videos(channel_uid)


# ============================================================
# Main Content
# ============================================================
st.title("📈 YouTube Analytics - Data Visualization")
st.markdown("---")

if df.empty:
    st.warning("⚠️ No data available. Please insert data first using Task 8!")
    st.stop()


# ============================================================
# 1️⃣ Line Chart - Views Over Time
# ============================================================
st.header("1️⃣ Views Over Time")
st.markdown("This line chart shows how video views have changed over time, helping identify content performance trends.")

# Aggregate views by date
views_over_time = df.groupby('date')['view_count'].sum().reset_index()
views_over_time = views_over_time.sort_values('date')

# Create line chart
fig_line = px.line(
    views_over_time, 
    x='date', 
    y='view_count',
    title='📈 Video Views Over Time',
    labels={'date': 'Date', 'view_count': 'Total Views'},
    markers=True
)

fig_line.update_layout(
    xaxis_title="Date",
    yaxis_title="Total Views",
    hovermode="x unified",
    template="plotly_white"
)

fig_line.update_traces(
    line_color='#FF6B6B',
    marker=dict(size=8, color='#4ECDC4')
)

st.plotly_chart(fig_line, use_container_width=True)


# ============================================================
# 2️⃣ Bar Chart - Top 10 Most Viewed Videos
# ============================================================
st.markdown("---")
st.header("2️⃣ Top 10 Most Viewed Videos")
st.markdown("This bar chart displays the top 10 videos with the highest view counts.")

# Get top 10 videos
top_videos = df.nlargest(10, 'view_count')[['title', 'channel_name', 'view_count', 'like_count', 'engagement_rate']]

# Create bar chart
fig_bar = px.bar(
    top_videos,
    x='view_count',
    y='title',
    orientation='h',
    title='🎬 Top 10 Most Viewed Videos',
    labels={'view_count': 'Views', 'title': 'Video Title', 'channel_name': 'Channel'},
    color='view_count',
    color_continuous_scale='Viridis',
    hover_data=['channel_name', 'like_count', 'engagement_rate']
)

fig_bar.update_layout(
    yaxis={'categoryorder': 'total ascending'},
    xaxis_title="Views",
    yaxis_title="Video Title",
    template="plotly_white",
    height=500
)

st.plotly_chart(fig_bar, use_container_width=True)


# ============================================================
# 3️⃣ Pie Chart - Video Distribution
# ============================================================
st.markdown("---")
st.header("3️⃣ Video Distribution")
st.markdown("This pie chart shows how videos are distributed across different time periods.")

# Distribution type selector
dist_type = st.radio(
    "Select Distribution Type:",
    ["By Year", "By Month"],
    horizontal=True
)

if dist_type == "By Year":
    # Video count by year
    year_dist = df.groupby('year').size().reset_index(name='video_count')
    
    fig_pie = px.pie(
        year_dist,
        values='video_count',
        names='year',
        title='📊 Video Distribution by Year',
        color_discrete_sequence=px.colors.qualitative.Set3,
        hole=0.4
    )
    
    fig_pie.update_traces(
        textposition='inside',
        textinfo='percent+label'
    )
    
else:
    # Video count by month
    month_dist = df.groupby('month_name').size().reset_index(name='video_count')
    
    # Order months correctly
    month_order = ['January', 'February', 'March', 'April', 'May', 'June', 
                  'July', 'August', 'September', 'October', 'November', 'December']
    month_dist['month_name'] = pd.Categorical(month_dist['month_name'], categories=month_order, ordered=True)
    month_dist = month_dist.sort_values('month_name')
    
    fig_pie = px.pie(
        month_dist,
        values='video_count',
        names='month_name',
        title='📊 Video Distribution by Month',
        color_discrete_sequence=px.colors.qualitative.Pastel,
        hole=0.4
    )
    
    fig_pie.update_traces(
        textposition='inside',
        textinfo='percent+label'
    )

fig_pie.update_layout(template="plotly_white")
st.plotly_chart(fig_pie, use_container_width=True)


# ============================================================
# 4️⃣ Scatter Plot - Views vs Engagement
# ============================================================
st.markdown("---")
st.header("4️⃣ Views vs Engagement Relationship")
st.markdown("This scatter plot visualizes the relationship between video views and engagement rate.")

# Clean data - remove NaN values
df_clean = df.dropna(subset=['view_count', 'engagement_rate', 'like_count'])
df_clean = df_clean[df_clean['like_count'] > 0]  # Remove zero likes for better visualization

if not df_clean.empty:
    # Create scatter plot
    fig_scatter = px.scatter(
        df_clean,
        x='view_count',
        y='engagement_rate',
        size='like_count',
        color='channel_name',
        hover_name='title',
        title='🔍 Views vs Engagement Rate',
        labels={
            'view_count': 'Views',
            'engagement_rate': 'Engagement Rate (%)',
            'channel_name': 'Channel',
            'like_count': 'Likes'
        },
        color_discrete_sequence=px.colors.qualitative.Bold
    )

    fig_scatter.update_layout(
        xaxis_title="Views",
        yaxis_title="Engagement Rate (%)",
        template="plotly_white",
        xaxis_type="log"  # Log scale for better visualization
    )

    fig_scatter.update_traces(
        marker=dict(
            line=dict(width=1, color='DarkSlateGrey')
        )
    )

    st.plotly_chart(fig_scatter, use_container_width=True)
else:
    st.warning("Not enough data for scatter plot visualization.")


# ============================================================
# Additional: Channel-wise comparison
# ============================================================
if selected_view == "All Channels":
    st.markdown("---")
    st.header("5️⃣ Channel Performance Comparison")
    st.markdown("Compare performance metrics across different channels.")
    
    # Channel summary
    channel_summary = df.groupby('channel_name').agg({
        'view_count': ['sum', 'mean'],
        'like_count': 'sum',
        'comment_count': 'sum',
        'title': 'count'
    }).reset_index()
    
    channel_summary.columns = ['Channel', 'Total Views', 'Avg Views', 'Total Likes', 'Total Comments', 'Video Count']
    
    # Bar chart comparison
    fig_compare = px.bar(
        channel_summary,
        x='Channel',
        y='Total Views',
        title='📊 Total Views by Channel',
        color='Channel',
        text='Total Views'
    )
    
    fig_compare.update_layout(
        xaxis_title="Channel",
        yaxis_title="Total Views",
        template="plotly_white"
    )
    
    fig_compare.update_traces(textposition='outside')
    
    st.plotly_chart(fig_compare, use_container_width=True)


# ============================================================
# Footer
# ============================================================
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        <p>📊 YouTube Analytics Dashboard | Task 12 - Data Visualization Part 1</p>
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# Run the app
# ============================================================
if __name__ == "__main__":
    print("📈 Task 12 - Data Visualization Part 1")
    print("Run with: streamlit run app/app_task12.py")
