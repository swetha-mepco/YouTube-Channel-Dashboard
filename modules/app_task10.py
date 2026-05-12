import streamlit as st
import pandas as pd

from data_processing.metrics_calculator import (
    get_channel_metrics,
    get_channel_summary,
    calculate_engagement_rate,
    calculate_content_performance_score,
    benchmark_videos,
    analyze_optimal_posting_time,
    analyze_day_of_week,
    trend_analysis,
    calculate_subscriber_to_view_ratio,
)

from database.db import get_session
from sqlalchemy import text


# ============================================================
# Helper Function
# ============================================================
def load_data():
    """Load video data with calculated metrics."""

    try:
        df = get_channel_metrics()
        return df

    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return pd.DataFrame()


# ============================================================
# MAIN FUNCTION
# ============================================================
def run():

    st.title("🔍 Analyse Channels")

    st.markdown(
        "Calculate derived metrics and KPIs from raw YouTube data"
    )

    st.markdown("---")

    # ============================================================
    # 1️⃣ Channel Summary
    # ============================================================
    st.header("1️⃣ Channel Summary")

    session = get_session()

    channel_query = text(
        """
        SELECT channel_uid, name
        FROM channels
        """
    )

    channels = session.execute(channel_query).fetchall()

    session.close()

    if channels:

        channel_options = [
            "All Channels"
        ] + [
            f"{c[1]} ({c[0]})"
            for c in channels
        ]

        selected = st.selectbox(
            "Select Channel",
            channel_options,
        )

        if selected == "All Channels":

            df = load_data()

        else:

            channel_uid = (
                selected.split("(")[1]
                .replace(")", "")
            )

            df = get_channel_metrics(
                channel_uid
            )

            summary = get_channel_summary(
                channel_uid
            )

            if summary:

                st.subheader(
                    f"📺 {summary['channel_name']}"
                )

                col1, col2, col3, col4 = st.columns(4)

                col1.metric(
                    "Subscribers",
                    f"{summary['total_subscribers']:,}",
                )

                col2.metric(
                    "Total Views",
                    f"{summary['total_channel_views']:,}",
                )

                col3.metric(
                    "Total Videos",
                    summary["total_videos"],
                )

                col4.metric(
                    "Avg Views/Video",
                    f"{summary['avg_views_per_video']:,.0f}",
                )

                col1, col2, col3, col4 = st.columns(4)

                col1.metric(
                    "Avg Likes/Video",
                    f"{summary['avg_likes_per_video']:,.0f}",
                )

                col2.metric(
                    "Avg Comments/Video",
                    f"{summary['avg_comments_per_video']:,.0f}",
                )

                col3.metric(
                    "Engagement Rate",
                    f"{summary['engagement_rate']:.2f}%",
                )

                col4.metric(
                    "Sub to View Ratio",
                    f"{summary['subscriber_to_view_ratio']:.2f}",
                )

    else:

        st.warning(
            "⚠️ No channels found. Please add data first."
        )

        return

    # ============================================================
    # 2️⃣ Video Metrics Table
    # ============================================================
    st.markdown("---")

    st.header(
        "2️⃣ Video Metrics with Derived KPIs"
    )

    if not df.empty:

        display_cols = [
            "title",
            "view_count",
            "like_count",
            "comment_count",
            "engagement_rate",
            "performance_score",
            "performance_rating",
        ]

        available_cols = [
            c for c in display_cols
            if c in df.columns
        ]

        st.dataframe(
            df[available_cols],
            use_container_width=True,
        )

    else:

        st.warning(
            "No video data available."
        )

    # ============================================================
    # 3️⃣ Engagement Rate Analysis
    # ============================================================
    st.markdown("---")

    st.header(
        "3️⃣ Engagement Rate Analysis"
    )

    if (
        not df.empty
        and "engagement_rate" in df.columns
    ):

        col1, col2 = st.columns(2)

        with col1:

            st.subheader(
                "Top 10 by Engagement Rate"
            )

            top_engagement = df.nlargest(
                10,
                "engagement_rate",
            )[
                [
                    "title",
                    "engagement_rate",
                ]
            ]

            st.dataframe(
                top_engagement,
                use_container_width=True,
            )

        with col2:

            st.subheader(
                "Engagement Rate Distribution"
            )

            df["engagement_category"] = pd.cut(
                df["engagement_rate"],
                bins=[0, 1, 3, 5, 100],
                labels=[
                    "Low (<1%)",
                    "Medium (1-3%)",
                    "High (3-5%)",
                    "Very High (>5%)",
                ],
            )

            engagement_dist = (
                df["engagement_category"]
                .value_counts()
            )

            st.bar_chart(
                engagement_dist
            )

    # ============================================================
    # 4️⃣ Performance Score Analysis
    # ============================================================
    st.markdown("---")

    st.header(
        "4️⃣ Content Performance Score"
    )

    if (
        not df.empty
        and "performance_score"
        in df.columns
    ):

        st.subheader(
            "Top 10 Performers"
        )

        top_performers = df.nlargest(
            10,
            "performance_score",
        )[
            [
                "title",
                "performance_score",
                "view_count",
            ]
        ]

        st.dataframe(
            top_performers,
            use_container_width=True,
        )

        st.bar_chart(
            top_performers.set_index(
                "title"
            )["performance_score"]
        )

    # ============================================================
    # 5️⃣ Video Benchmark
    # ============================================================
    st.markdown("---")

    st.header(
        "5️⃣ Video Performance Benchmark"
    )

    if (
        not df.empty
        and "performance_rating"
        in df.columns
    ):

        rating_counts = (
            df["performance_rating"]
            .value_counts()
        )

        col1, col2 = st.columns(2)

        with col1:

            st.subheader(
                "Rating Distribution"
            )

            st.write(
                rating_counts
            )

        with col2:

            st.subheader(
                "Above vs Below Average"
            )

            st.bar_chart(
                rating_counts
            )

        st.subheader(
            "Videos vs Channel Average"
        )

        vs_avg_cols = [
            "title",
            "view_count",
            "views_vs_avg",
            "likes_vs_avg",
            "engagement_vs_avg",
        ]

        available_vs = [
            c for c in vs_avg_cols
            if c in df.columns
        ]

        st.dataframe(
            df[available_vs],
            use_container_width=True,
        )

    # ============================================================
    # 6️⃣ Optimal Posting Time
    # ============================================================
    st.markdown("---")

    st.header(
        "6️⃣ Optimal Posting Time Analysis"
    )

    if not df.empty:

        hourly = analyze_optimal_posting_time(
            df
        )

        if not hourly.empty:

            st.subheader(
                "Average Views by Hour of Day"
            )

            st.dataframe(
                hourly,
                use_container_width=True,
            )

            st.line_chart(
                hourly.set_index(
                    "Hour"
                )["Avg_Views"]
            )

    # ============================================================
    # 7️⃣ Day of Week Analysis
    # ============================================================
    st.markdown("---")

    st.header(
        "7️⃣ Day of Week Analysis"
    )

    if not df.empty:

        day_stats = analyze_day_of_week(
            df
        )

        if not day_stats.empty:

            st.subheader(
                "Performance by Day of Week"
            )

            st.dataframe(
                day_stats,
                use_container_width=True,
            )

            col1, col2 = st.columns(2)

            with col1:

                st.bar_chart(
                    day_stats.set_index(
                        "Day"
                    )["Avg_Views"]
                )

            with col2:

                st.bar_chart(
                    day_stats.set_index(
                        "Day"
                    )["Video_Count"]
                )

    # ============================================================
    # 8️⃣ Trend Analysis
    # ============================================================
    st.markdown("---")

    st.header(
        "8️⃣ Trend Analysis"
    )

    if not df.empty:

        trend_period = st.selectbox(
            "Select Period",
            [
                "daily",
                "weekly",
                "monthly",
            ],
        )

        trend_df = trend_analysis(
            df,
            trend_period,
        )

        if not trend_df.empty:

            st.subheader(
                f"{trend_period.capitalize()} Trends"
            )

            st.dataframe(
                trend_df,
                use_container_width=True,
            )

            st.line_chart(
                trend_df.set_index(
                    "Period"
                )["Total_Views"]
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