"""
Task 13: Data Visualization - Charts and Graphs (Part 2)
=======================================================
This module creates advanced visualizations:
1. Heatmap - Upload frequency across days of week and months
2. Histogram - View count distribution
3. Multi-line chart - Engagement metrics over time
4. Funnel chart - Performance drop-off
5. Download functionality for charts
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
    page_title="YouTube Dashboard - Advanced Visualizations",
    page_icon="📊",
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
        df['day_of_week'] = df['published_at'].dt.day_name()
        df['day_num'] = df['published_at'].dt.dayofweek
        df['hour'] = df['published_at'].dt.hour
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
        df['day_of_week'] = df['published_at'].dt.day_name()
        df['day_num'] = df['published_at'].dt.dayofweek
        df['hour'] = df['published_at'].dt.hour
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

# Download options
st.sidebar.divider()
st.sidebar.title("💾 Download Options")
download_format = st.sidebar.selectbox("Select Download Format", ["PNG", "SVG", "PDF", "HTML"])


# ============================================================
# Main Content
# ============================================================
st.title("📊 YouTube Analytics - Advanced Visualizations")
st.markdown("---")

if df.empty:
    st.warning("⚠️ No data available. Please insert data first using Task 8!")
    st.stop()


# ============================================================
# 1️⃣ Heatmap - Upload Frequency
# ============================================================
st.header("1️⃣ Upload Frequency Heatmap")
st.markdown("This heatmap shows video upload frequency across days of the week and months.")

# Create pivot table for heatmap
heatmap_data = df.groupby(['day_num', 'day_of_week', 'month', 'month_name']).size().reset_index(name='upload_count')

# Get unique months and days
days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
months_order = ['January', 'February', 'March', 'April', 'May', 'June', 
                'July', 'August', 'September', 'October', 'November', 'December']

# Create heatmap data
pivot_data = heatmap_data.pivot_table(
    index='day_of_week', 
    columns='month_name', 
    values='upload_count', 
    aggfunc='sum',
    fill_value=0
)

# Reorder
pivot_data = pivot_data.reindex(days_order)
pivot_data = pivot_data.reindex(columns=[m for m in months_order if m in pivot_data.columns])

# Create heatmap
fig_heatmap = go.Figure(data=go.Heatmap(
    z=pivot_data.values,
    x=pivot_data.columns,
    y=pivot_data.index,
    colorscale='Blues',
    hovertemplate='Day: %{y}<br>Month: %{x}<br>Uploads: %{z}<extra></extra>'
))

fig_heatmap.update_layout(
    title='📅 Upload Frequency Heatmap',
    xaxis_title="Month",
    yaxis_title="Day of Week",
    template="plotly_white"
)

st.plotly_chart(fig_heatmap, use_container_width=True)

# Download button for heatmap
col1, col2, col3 = st.columns([1, 1, 2])
with col1:
    try:
        st.download_button(
            label="📥 Download Heatmap",
            data=fig_heatmap.to_image(format=download_format.lower()),
            file_name=f"heatmap.{download_format.lower()}",
            mime=f"image/{download_format.lower()}"
        )
    except Exception:
        st.info("💡 Install kaleido for downloads: pip install kaleido")


# ============================================================
# 2️⃣ Histogram - View Count Distribution
# ============================================================
st.markdown("---")
st.header("2️⃣ View Count Distribution")
st.markdown("This histogram displays the distribution of view counts to identify performance patterns.")

# View count range selector
view_range = st.slider(
    "Select View Count Range",
    min_value=int(df['view_count'].min()),
    max_value=int(df['view_count'].quantile(0.95)),  # 95th percentile
    value=(int(df['view_count'].min()), int(df['view_count'].quantile(0.75)))
)

# Filter data
filtered_df = df[(df['view_count'] >= view_range[0]) & (df['view_count'] <= view_range[1])]

# Create histogram
fig_hist = px.histogram(
    filtered_df,
    x='view_count',
    nbins=30,
    title='📊 View Count Distribution',
    labels={'view_count': 'Views', 'count': 'Number of Videos'},
    color_discrete_sequence=['#4ECDC4']
)

fig_hist.update_layout(
    xaxis_title="Views",
    yaxis_title="Number of Videos",
    template="plotly_white",
    bargap=0.1
)

fig_hist.update_traces(
    marker_line_color='white',
    marker_line_width=1.5
)

st.plotly_chart(fig_hist, use_container_width=True)

# Statistics
st.info(f"""
📈 **Distribution Statistics:**
- Total Videos: {len(filtered_df)}
- Mean Views: {filtered_df['view_count'].mean():,.0f}
- Median Views: {filtered_df['view_count'].median():,.0f}
- Std Dev: {filtered_df['view_count'].std():,.0f}
""")

# Download button
with col2:
    try:
        st.download_button(
            label="📥 Download Histogram",
            data=fig_hist.to_image(format=download_format.lower()),
            file_name=f"histogram.{download_format.lower()}",
            mime=f"image/{download_format.lower()}"
        )
    except Exception:
        st.info("💡 Install kaleido for downloads")


# ============================================================
# 3️⃣ Multi-line Chart - Engagement Metrics Over Time
# ============================================================
st.markdown("---")
st.header("3️⃣ Engagement Metrics Over Time")
st.markdown("This multi-line chart compares views, likes, and comments trends over time.")

# Aggregate by month
monthly_data = df.groupby(df['published_at'].dt.to_period('M')).agg({
    'view_count': 'sum',
    'like_count': 'sum',
    'comment_count': 'sum'
}).reset_index()

monthly_data['period'] = monthly_data['published_at'].astype(str)

# Create multi-line chart
fig_multi = go.Figure()

fig_multi.add_trace(go.Scatter(
    x=monthly_data['period'],
    y=monthly_data['view_count'],
    mode='lines+markers',
    name='Views',
    line=dict(color='#FF6B6B', width=3),
    marker=dict(size=8)
))

fig_multi.add_trace(go.Scatter(
    x=monthly_data['period'],
    y=monthly_data['like_count'],
    mode='lines+markers',
    name='Likes',
    line=dict(color='#4ECDC4', width=3),
    marker=dict(size=8)
))

fig_multi.add_trace(go.Scatter(
    x=monthly_data['period'],
    y=monthly_data['comment_count'],
    mode='lines+markers',
    name='Comments',
    line=dict(color='#45B7D1', width=3),
    marker=dict(size=8)
))

fig_multi.update_layout(
    title='📈 Engagement Metrics Over Time',
    xaxis_title="Month",
    yaxis_title="Count",
    hovermode="x unified",
    template="plotly_white",
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    )
)

st.plotly_chart(fig_multi, use_container_width=True)

# Download button
with col3:
    try:
        st.download_button(
            label="📥 Download Multi-line Chart",
            data=fig_multi.to_image(format=download_format.lower()),
            file_name=f"engagement_trends.{download_format.lower()}",
            mime=f"image/{download_format.lower()}"
        )
    except Exception:
        st.info("💡 Install kaleido for downloads")


# ============================================================
# 4️⃣ Funnel Chart - Performance Drop-off
# ============================================================
st.markdown("---")
st.header("4️⃣ Performance Funnel")
st.markdown("This funnel chart shows the drop-off from views to likes to comments.")

# Aggregate metrics
total_views = df['view_count'].sum()
total_likes = df['like_count'].sum()
total_comments = df['comment_count'].sum()

# Create funnel
fig_funnel = go.Figure(go.Funnel(
    y=['Views', 'Likes', 'Comments'],
    x=[total_views, total_likes, total_comments],
    textinfo="value+percent initial",
    marker=dict(
        color=['#FF6B6B', '#4ECDC4', '#45B7D1']
    )
))

fig_funnel.update_layout(
    title='📉 Performance Funnel (Views → Likes → Comments)',
    template="plotly_white"
)

st.plotly_chart(fig_funnel, use_container_width=True)

# Funnel statistics
col1, col2 = st.columns(2)
with col1:
    conversion_likes = (total_likes / total_views * 100) if total_views > 0 else 0
    st.metric("Views to Likes Conversion", f"{conversion_likes:.2f}%")
with col2:
    conversion_comments = (total_comments / total_views * 100) if total_views > 0 else 0
    st.metric("Views to Comments Conversion", f"{conversion_comments:.2f}%")


# ============================================================
# 5️⃣ Additional Charts - Hourly Analysis
# ============================================================
st.markdown("---")
st.header("5️⃣ Optimal Posting Time Analysis")
st.markdown("Analyze which hours and days get the highest average views.")

# Hourly analysis
hourly_views = df.groupby('hour')['view_count'].mean().reset_index()
hourly_views.columns = ['Hour', 'Avg_Views']

# Create bar chart for hourly
fig_hourly = px.bar(
    hourly_views,
    x='Hour',
    y='Avg_Views',
    title='⏰ Average Views by Hour of Day',
    labels={'Hour': 'Hour of Day (24h)', 'Avg_Views': 'Average Views'},
    color='Avg_Views',
    color_continuous_scale='Viridis'
)

fig_hourly.update_layout(
    xaxis_title="Hour of Day",
    yaxis_title="Average Views",
    template="plotly_white"
)

st.plotly_chart(fig_hourly, use_container_width=True)


# ============================================================
# 6️⃣ Day of Week Analysis
# ============================================================
st.markdown("---")
st.header("6️⃣ Day of Week Performance")
st.markdown("Compare video performance across different days of the week.")

# Day of week analysis
day_stats = df.groupby('day_of_week').agg({
    'view_count': ['mean', 'sum', 'count'],
    'like_count': 'mean',
    'comment_count': 'mean'
}).reset_index()

day_stats.columns = ['Day', 'Avg_Views', 'Total_Views', 'Video_Count', 'Avg_Likes', 'Avg_Comments']

# Order days correctly
day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
day_stats['Day'] = pd.Categorical(day_stats['Day'], categories=day_order, ordered=True)
day_stats = day_stats.sort_values('Day')

# Create grouped bar chart
fig_day = go.Figure()

fig_day.add_trace(go.Bar(
    x=day_stats['Day'],
    y=day_stats['Avg_Views'],
    name='Avg Views',
    marker_color='#FF6B6B'
))

fig_day.add_trace(go.Bar(
    x=day_stats['Day'],
    y=day_stats['Video_Count'] * 100,  # Scaled for visibility
    name='Videos Uploaded (x100)',
    marker_color='#4ECDC4'
))

fig_day.update_layout(
    title='📊 Performance by Day of Week',
    xaxis_title="Day",
    yaxis_title="Value",
    barmode='group',
    template="plotly_white"
)

st.plotly_chart(fig_day, use_container_width=True)


# ============================================================
# Footer
# ============================================================
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        <p>📊 YouTube Analytics Dashboard | Task 13 - Data Visualization Part 2</p>
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# Run the app
# ============================================================
if __name__ == "__main__":
    print("📊 Task 13 - Data Visualization Part 2")
    print("Run with: streamlit run app/app_task13.py")
