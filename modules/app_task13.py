import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from database.db import get_session
from sqlalchemy import text


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_all_videos():

    session = get_session()

    query = text(
        """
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
        LEFT JOIN channels c
        ON v.channel_uid = c.channel_uid
        ORDER BY v.published_at DESC
        """
    )

    result = session.execute(query).fetchall()

    session.close()

    df = pd.DataFrame(
        result,
        columns=[
            "title",
            "channel_uid",
            "channel_name",
            "view_count",
            "like_count",
            "comment_count",
            "published_at",
            "duration",
        ],
    )

    if not df.empty:

        df["published_at"] = pd.to_datetime(
            df["published_at"]
        )

        df["engagement_rate"] = (
            (
                df["like_count"]
                + df["comment_count"]
            )
            / df["view_count"]
            * 100
        ).fillna(0)

        df["year"] = (
            df["published_at"].dt.year
        )

        df["month"] = (
            df["published_at"].dt.month
        )

        df["month_name"] = (
            df["published_at"].dt.month_name()
        )

        df["day_of_week"] = (
            df["published_at"].dt.day_name()
        )

        df["day_num"] = (
            df["published_at"].dt.dayofweek
        )

        df["hour"] = (
            df["published_at"].dt.hour
        )

        df["date"] = (
            df["published_at"].dt.date
        )

    return df


def get_channel_videos(channel_uid):

    session = get_session()

    query = text(
        """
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
        LEFT JOIN channels c
        ON v.channel_uid = c.channel_uid
        WHERE v.channel_uid = :channel_uid
        ORDER BY v.published_at DESC
        """
    )

    result = session.execute(
        query,
        {"channel_uid": channel_uid},
    ).fetchall()

    session.close()

    df = pd.DataFrame(
        result,
        columns=[
            "title",
            "channel_uid",
            "channel_name",
            "view_count",
            "like_count",
            "comment_count",
            "published_at",
            "duration",
        ],
    )

    if not df.empty:

        df["published_at"] = pd.to_datetime(
            df["published_at"]
        )

        df["engagement_rate"] = (
            (
                df["like_count"]
                + df["comment_count"]
            )
            / df["view_count"]
            * 100
        ).fillna(0)

        df["year"] = (
            df["published_at"].dt.year
        )

        df["month"] = (
            df["published_at"].dt.month
        )

        df["month_name"] = (
            df["published_at"].dt.month_name()
        )

        df["day_of_week"] = (
            df["published_at"].dt.day_name()
        )

        df["day_num"] = (
            df["published_at"].dt.dayofweek
        )

        df["hour"] = (
            df["published_at"].dt.hour
        )

        df["date"] = (
            df["published_at"].dt.date
        )

    return df


def get_all_channels():

    session = get_session()

    query = text(
        """
        SELECT channel_uid, name
        FROM channels
        ORDER BY name
        """
    )

    result = session.execute(query).fetchall()

    session.close()

    return pd.DataFrame(
        result,
        columns=[
            "channel_uid",
            "name",
        ],
    )


# ============================================================
# MAIN FUNCTION
# ============================================================

def run():

    # ========================================================
    # Sidebar
    # ========================================================

    st.sidebar.title("🎛️ Filters")

    channels_df = get_all_channels()

    channel_options = (
        ["All Channels"]
        + channels_df["name"].tolist()
    )

    selected_view = st.sidebar.selectbox(
        "Select Channel View",
        channel_options,
    )

    if selected_view == "All Channels":

        df = get_all_videos()

    else:

        channel_uid = channels_df[
            channels_df["name"]
            == selected_view
        ]["channel_uid"].values[0]

        df = get_channel_videos(
            channel_uid
        )

    # ========================================================
    # Main Title
    # ========================================================

    st.title(
        "📊 YouTube Analytics - Advanced Visualizations"
    )

    st.markdown("---")

    if df.empty:

        st.warning(
            "⚠️ No data available."
        )

        return

    # ========================================================
    # Heatmap
    # ========================================================

    st.header("1️⃣ Upload Frequency Heatmap")

    heatmap_data = (
        df.groupby(
            [
                "day_of_week",
                "month_name",
            ]
        )
        .size()
        .reset_index(
            name="upload_count"
        )
    )

    pivot_data = (
        heatmap_data.pivot_table(
            index="day_of_week",
            columns="month_name",
            values="upload_count",
            fill_value=0,
        )
    )

    fig_heatmap = go.Figure(
        data=go.Heatmap(
            z=pivot_data.values,
            x=pivot_data.columns,
            y=pivot_data.index,
            colorscale="Blues",
        )
    )

    fig_heatmap.update_layout(
        title="📅 Upload Frequency Heatmap",
        template="plotly_white",
    )

    st.plotly_chart(
        fig_heatmap,
        use_container_width=True,
    )

    # ========================================================
    # Histogram
    # ========================================================

    st.markdown("---")

    st.header(
        "2️⃣ View Count Distribution"
    )

    fig_hist = px.histogram(
        df,
        x="view_count",
        nbins=30,
        title="📊 View Count Distribution",
    )

    st.plotly_chart(
        fig_hist,
        use_container_width=True,
    )

    # ========================================================
    # Multi Line Chart
    # ========================================================

    st.markdown("---")

    st.header(
        "3️⃣ Engagement Metrics Over Time"
    )

    monthly_data = (
        df.groupby(
            df["published_at"]
            .dt.to_period("M")
        )
        .agg(
            {
                "view_count": "sum",
                "like_count": "sum",
                "comment_count": "sum",
            }
        )
        .reset_index()
    )

    monthly_data["period"] = (
        monthly_data[
            "published_at"
        ].astype(str)
    )

    fig_multi = go.Figure()

    fig_multi.add_trace(
        go.Scatter(
            x=monthly_data["period"],
            y=monthly_data["view_count"],
            mode="lines+markers",
            name="Views",
        )
    )

    fig_multi.add_trace(
        go.Scatter(
            x=monthly_data["period"],
            y=monthly_data["like_count"],
            mode="lines+markers",
            name="Likes",
        )
    )

    fig_multi.add_trace(
        go.Scatter(
            x=monthly_data["period"],
            y=monthly_data["comment_count"],
            mode="lines+markers",
            name="Comments",
        )
    )

    fig_multi.update_layout(
        title="📈 Engagement Metrics Over Time",
        template="plotly_white",
    )

    st.plotly_chart(
        fig_multi,
        use_container_width=True,
    )

    # ========================================================
    # Funnel Chart
    # ========================================================

    st.markdown("---")

    st.header(
        "4️⃣ Performance Funnel"
    )

    total_views = df["view_count"].sum()
    total_likes = df["like_count"].sum()
    total_comments = df["comment_count"].sum()

    fig_funnel = go.Figure(
        go.Funnel(
            y=[
                "Views",
                "Likes",
                "Comments",
            ],
            x=[
                total_views,
                total_likes,
                total_comments,
            ],
        )
    )

    fig_funnel.update_layout(
        title="📉 Performance Funnel",
        template="plotly_white",
    )

    st.plotly_chart(
        fig_funnel,
        use_container_width=True,
    )

    # ========================================================
    # Hourly Analysis
    # ========================================================

    st.markdown("---")

    st.header(
        "5️⃣ Optimal Posting Time Analysis"
    )

    hourly_views = (
        df.groupby("hour")[
            "view_count"
        ]
        .mean()
        .reset_index()
    )

    hourly_views.columns = [
        "Hour",
        "Avg_Views",
    ]

    fig_hourly = px.bar(
        hourly_views,
        x="Hour",
        y="Avg_Views",
        title="⏰ Average Views by Hour",
    )

    st.plotly_chart(
        fig_hourly,
        use_container_width=True,
    )

    # ========================================================
    # Day Analysis
    # ========================================================

    st.markdown("---")

    st.header(
        "6️⃣ Day of Week Performance"
    )

    day_stats = (
        df.groupby("day_of_week")
        .agg(
            {
                "view_count": "mean",
                "like_count": "mean",
            }
        )
        .reset_index()
    )

    fig_day = px.bar(
        day_stats,
        x="day_of_week",
        y="view_count",
        title="📊 Average Views by Day",
    )

    st.plotly_chart(
        fig_day,
        use_container_width=True,
    )

    # ========================================================
    # Footer
    # ========================================================

    st.markdown("---")

    st.markdown(
        """
        <div style='text-align: center; color: gray;'>
            <p>
                📊 YouTube Analytics Dashboard                
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )