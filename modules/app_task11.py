import streamlit as st
import pandas as pd

from database.db import get_session
from sqlalchemy import text
from data_processing.metrics_calculator import (
    get_channel_summary,
    get_channel_metrics,
)


# ============================================================
# Helper Functions
# ============================================================
def get_all_channels():

    session = get_session()

    query = text(
        """
        SELECT channel_uid, name, subscribers, total_views, total_videos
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
            "subscribers",
            "total_views",
            "total_videos",
        ],
    )


def get_channel_data(channel_uid):

    session = get_session()

    query = text(
        """
        SELECT 
            v.title,
            v.view_count,
            v.like_count,
            v.comment_count,
            v.published_at,
            v.duration
        FROM videos v
        WHERE v.channel_uid = :channel_uid
        ORDER BY v.published_at DESC
        """
    )

    result = session.execute(
        query,
        {"channel_uid": channel_uid}
    ).fetchall()

    session.close()

    return pd.DataFrame(
        result,
        columns=[
            "title",
            "view_count",
            "like_count",
            "comment_count",
            "published_at",
            "duration",
        ],
    )


# ============================================================
# Metric Cards
# ============================================================
def display_metric_cards(summary):

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "👥 Subscribers",
            f"{summary['total_subscribers']:,}"
        )

    with col2:
        st.metric(
            "🎬 Total Videos",
            f"{summary['total_videos']:,}"
        )

    with col3:
        st.metric(
            "👁 Total Views",
            f"{summary['total_channel_views']:,}"
        )

    with col4:
        st.metric(
            "💬 Engagement Rate",
            f"{summary['engagement_rate']:.2f}%"
        )


# ============================================================
# MAIN FUNCTION
# ============================================================
def run():

    # ========================================================
    # Sidebar
    # ========================================================
    st.sidebar.title("📺 Channel Selection")

    channels_df = get_all_channels()

    if channels_df.empty:
        st.warning("⚠️ No channels found.")
        return

    channel_list = channels_df["name"].tolist()

    channel_dict = dict(
        zip(
            channels_df["name"],
            channels_df["channel_uid"]
        )
    )

    selected_channel = st.sidebar.selectbox(
        "Select Channel",
        ["All Channels"] + channel_list
    )

    # ========================================================
    # Date Filter
    # ========================================================
    st.sidebar.divider()

    st.sidebar.title("📅 Date Range")

    date_options = [
        "All Time",
        "Last 7 Days",
        "Last 30 Days",
        "Last 90 Days",
        "Custom"
    ]

    selected_date_range = st.sidebar.selectbox(
        "Select Time Period",
        date_options
    )

    if selected_date_range == "Custom":

        start_date = st.sidebar.date_input(
            "Start Date"
        )

        end_date = st.sidebar.date_input(
            "End Date"
        )

    # ========================================================
    # Comparison
    # ========================================================
    st.sidebar.divider()

    st.sidebar.title("🔄 Comparison")

    enable_comparison = st.sidebar.checkbox(
        "Enable Comparison"
    )

    if enable_comparison:

        selected_channels = st.sidebar.multiselect(
            "Select Channels",
            channel_list
        )

    else:

        selected_channels = []

    # ========================================================
    # Main Title
    # ========================================================
    st.title("📊 YouTube Channel Overview Dashboard")

    st.markdown("---")

    # ========================================================
    # Single Channel
    # ========================================================
    if selected_channel != "All Channels":

        channel_uid = channel_dict[selected_channel]

        summary = get_channel_summary(channel_uid)

        if summary:

            st.subheader(
                f"📺 {summary['channel_name']}"
            )

            display_metric_cards(summary)

            # =================================================
            # Additional Metrics
            # =================================================
            st.markdown("---")

            st.subheader("📈 Additional Metrics")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.info(
                    f"Avg Views per Video: "
                    f"{summary['avg_views_per_video']:,.0f}"
                )

            with col2:
                st.info(
                    f"Avg Likes per Video: "
                    f"{summary['avg_likes_per_video']:,.0f}"
                )

            with col3:
                st.info(
                    f"Avg Comments per Video: "
                    f"{summary['avg_comments_per_video']:,.0f}"
                )

            col4, col5 = st.columns(2)

            with col4:
                st.success(
                    f"Subscriber/View Ratio: "
                    f"{summary['subscriber_to_view_ratio']:.2f}"
                )

            with col5:

                total_likes = (
                    summary["avg_likes_per_video"]
                    * summary["total_videos"]
                )

                st.warning(
                    f"Total Likes: "
                    f"{total_likes:,.0f}"
                )

            # =================================================
            # Videos
            # =================================================
            videos_df = get_channel_data(channel_uid)

            if not videos_df.empty:

                videos_df["published_at"] = pd.to_datetime(
                    videos_df["published_at"]
                )

                # =============================================
                # Date Filter Logic
                # =============================================
                if selected_date_range == "Last 7 Days":

                    cutoff = (
                        pd.Timestamp.now()
                        - pd.Timedelta(days=7)
                    )

                    videos_df = videos_df[
                        videos_df["published_at"] >= cutoff
                    ]

                elif selected_date_range == "Last 30 Days":

                    cutoff = (
                        pd.Timestamp.now()
                        - pd.Timedelta(days=30)
                    )

                    videos_df = videos_df[
                        videos_df["published_at"] >= cutoff
                    ]

                elif selected_date_range == "Last 90 Days":

                    cutoff = (
                        pd.Timestamp.now()
                        - pd.Timedelta(days=90)
                    )

                    videos_df = videos_df[
                        videos_df["published_at"] >= cutoff
                    ]

                elif selected_date_range == "Custom":

                    videos_df = videos_df[
                        (
                            videos_df["published_at"]
                            >= pd.to_datetime(start_date)
                        )
                        &
                        (
                            videos_df["published_at"]
                            <= pd.to_datetime(end_date)
                        )
                    ]

                # =============================================
                # Recent Videos
                # =============================================
                st.markdown("---")

                st.subheader("🎬 Recent Videos")

                for _, row in videos_df.head(10).iterrows():

                    with st.expander(
                        f"📌 {row['title']}"
                    ):

                        col1, col2, col3 = st.columns(3)

                        col1.metric(
                            "Views",
                            f"{row['view_count']:,}"
                        )

                        col2.metric(
                            "Likes",
                            f"{row['like_count']:,}"
                        )

                        col3.metric(
                            "Comments",
                            f"{row['comment_count']:,}"
                        )

                        st.write(
                            f"Published: "
                            f"{row['published_at']}"
                        )

    # ========================================================
    # All Channels
    # ========================================================
    else:

        st.subheader("📊 All Channels Overview")

        st.dataframe(
            channels_df,
            use_container_width=True
        )

        st.markdown("---")

        st.subheader("📈 Platform Summary")

        col1, col2, col3, col4 = st.columns(4)

        total_subs = channels_df["subscribers"].sum()

        total_videos = channels_df[
            "total_videos"
        ].sum()

        total_views = channels_df[
            "total_views"
        ].sum()

        col1.metric(
            "Subscribers",
            f"{total_subs:,}"
        )

        col2.metric(
            "Videos",
            f"{total_videos:,}"
        )

        col3.metric(
            "Views",
            f"{total_views:,}"
        )

        col4.metric(
            "Channels",
            f"{len(channels_df)}"
        )

    # ========================================================
    # Comparison
    # ========================================================
    if enable_comparison and selected_channels:

        st.markdown("---")

        st.subheader("🔄 Channel Comparison")

        comparison_data = []

        for channel_name in selected_channels:

            channel_uid = channel_dict[channel_name]

            summary = get_channel_summary(channel_uid)

            if summary:

                comparison_data.append(
                    {
                        "Channel": channel_name,
                        "Subscribers":
                            summary["total_subscribers"],
                        "Videos":
                            summary["total_videos"],
                        "Views":
                            summary["total_channel_views"],
                        "Engagement":
                            f"{summary['engagement_rate']:.2f}%",
                    }
                )

        if comparison_data:

            comparison_df = pd.DataFrame(
                comparison_data
            )

            st.dataframe(
                comparison_df,
                use_container_width=True
            )

            st.subheader("📊 Visual Comparison")

            chart_data = pd.DataFrame(
                comparison_data
            )

            st.bar_chart(
                chart_data.set_index("Channel")[
                    "Subscribers"
                ]
            )

            st.bar_chart(
                chart_data.set_index("Channel")[
                    "Views"
                ]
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
        unsafe_allow_html=True
    )