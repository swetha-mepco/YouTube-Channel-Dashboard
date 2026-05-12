import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from database.db import get_session
from sqlalchemy import text


# ============================================================
# Helper Functions
# ============================================================
def get_all_videos():
    """Get all videos with channel information."""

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
            df["published_at"]
            .dt.year
        )

        df["month"] = (
            df["published_at"]
            .dt.month
        )

        df["month_name"] = (
            df["published_at"]
            .dt.month_name()
        )

        df["date"] = (
            df["published_at"]
            .dt.date
        )

    return df


def get_channel_videos(channel_uid):
    """Get videos for a specific channel."""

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
            df["published_at"]
            .dt.year
        )

        df["month"] = (
            df["published_at"]
            .dt.month
        )

        df["month_name"] = (
            df["published_at"]
            .dt.month_name()
        )

        df["date"] = (
            df["published_at"]
            .dt.date
        )

    return df


def get_all_channels():
    """Get all channels."""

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

    st.title("🎬 Videos Analytics")

    st.markdown("---")

    # ============================================================
    # Sidebar Filters
    # ============================================================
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

    # ============================================================
    # No Data
    # ============================================================
    if df.empty:

        st.warning(
            "⚠️ No data available."
        )

        return

    # ============================================================
    # 1️⃣ Views Over Time
    # ============================================================
    st.header("1️⃣ Views Over Time")

    views_over_time = (
        df.groupby("date")["view_count"]
        .sum()
        .reset_index()
    )

    views_over_time = (
        views_over_time.sort_values("date")
    )

    fig_line = px.line(
        views_over_time,
        x="date",
        y="view_count",
        title="📈 Video Views Over Time",
        labels={
            "date": "Date",
            "view_count": "Total Views",
        },
        markers=True,
    )

    fig_line.update_layout(
        template="plotly_white",
        hovermode="x unified",
    )

    st.plotly_chart(
        fig_line,
        use_container_width=True,
    )

    # ============================================================
    # 2️⃣ Top Videos
    # ============================================================
    st.markdown("---")

    st.header(
        "2️⃣ Top 10 Most Viewed Videos"
    )

    top_videos = df.nlargest(
        10,
        "view_count",
    )[
        [
            "title",
            "channel_name",
            "view_count",
            "like_count",
            "engagement_rate",
        ]
    ]

    fig_bar = px.bar(
        top_videos,
        x="view_count",
        y="title",
        orientation="h",
        title="🎬 Top Videos",
        color="view_count",
        hover_data=[
            "channel_name",
            "like_count",
            "engagement_rate",
        ],
    )

    fig_bar.update_layout(
        template="plotly_white",
        height=500,
    )

    st.plotly_chart(
        fig_bar,
        use_container_width=True,
    )

    # ============================================================
    # 3️⃣ Pie Chart
    # ============================================================
    st.markdown("---")

    st.header(
        "3️⃣ Video Distribution"
    )

    dist_type = st.radio(
        "Select Distribution Type",
        ["By Year", "By Month"],
        horizontal=True,
    )

    if dist_type == "By Year":

        year_dist = (
            df.groupby("year")
            .size()
            .reset_index(
                name="video_count"
            )
        )

        fig_pie = px.pie(
            year_dist,
            values="video_count",
            names="year",
            title="📊 Video Distribution by Year",
            hole=0.4,
        )

    else:

        month_dist = (
            df.groupby("month_name")
            .size()
            .reset_index(
                name="video_count"
            )
        )

        month_order = [
            "January",
            "February",
            "March",
            "April",
            "May",
            "June",
            "July",
            "August",
            "September",
            "October",
            "November",
            "December",
        ]

        month_dist["month_name"] = (
            pd.Categorical(
                month_dist["month_name"],
                categories=month_order,
                ordered=True,
            )
        )

        month_dist = (
            month_dist.sort_values(
                "month_name"
            )
        )

        fig_pie = px.pie(
            month_dist,
            values="video_count",
            names="month_name",
            title="📊 Video Distribution by Month",
            hole=0.4,
        )

    st.plotly_chart(
        fig_pie,
        use_container_width=True,
    )

    # ============================================================
    # 4️⃣ Scatter Plot
    # ============================================================
    st.markdown("---")

    st.header(
        "4️⃣ Views vs Engagement"
    )

    df_clean = df.dropna(
        subset=[
            "view_count",
            "engagement_rate",
            "like_count",
        ]
    )

    df_clean = df_clean[
        df_clean["like_count"] > 0
    ]

    if not df_clean.empty:

        fig_scatter = px.scatter(
            df_clean,
            x="view_count",
            y="engagement_rate",
            size="like_count",
            color="channel_name",
            hover_name="title",
            title="🔍 Views vs Engagement",
        )

        fig_scatter.update_layout(
            template="plotly_white",
            xaxis_type="log",
        )

        st.plotly_chart(
            fig_scatter,
            use_container_width=True,
        )

    else:

        st.warning(
            "Not enough data for scatter plot."
        )

    # ============================================================
    # 5️⃣ Channel Comparison
    # ============================================================
    if selected_view == "All Channels":

        st.markdown("---")

        st.header(
            "5️⃣ Channel Performance Comparison"
        )

        channel_summary = (
            df.groupby("channel_name")
            .agg(
                {
                    "view_count": [
                        "sum",
                        "mean",
                    ],
                    "like_count": "sum",
                    "comment_count": "sum",
                    "title": "count",
                }
            )
            .reset_index()
        )

        channel_summary.columns = [
            "Channel",
            "Total Views",
            "Avg Views",
            "Total Likes",
            "Total Comments",
            "Video Count",
        ]

        fig_compare = px.bar(
            channel_summary,
            x="Channel",
            y="Total Views",
            title="📊 Total Views by Channel",
            color="Channel",
            text="Total Views",
        )

        fig_compare.update_layout(
            template="plotly_white",
        )

        st.plotly_chart(
            fig_compare,
            use_container_width=True,
        )

    # ============================================================
    # Footer
    # ============================================================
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