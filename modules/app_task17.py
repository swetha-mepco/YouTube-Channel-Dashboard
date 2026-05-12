import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import time
import pandas as pd
from sqlalchemy import text

from database.db import get_session
from analytics_queries import (
    get_filtered_videos,
    get_channel_metrics,
    get_leaderboard,
    top_10_most_viewed,
    engagement_rate,
)


# ============================================================
# RUN FUNCTION
# ============================================================
def run():

    
    st.markdown("**Test caching, query speed, page loads, scalability.**")

    # ========================================================
    # Apply Indexes
    # ========================================================
    col1, col2 = st.columns(2)

    with col1:
        if st.button("🏎️ Apply DB Indexes", type="primary"):

            from create_indexes import create_performance_indexes

            create_performance_indexes()

            st.success("✅ Database indexes applied successfully!")

    # ========================================================
    # Tabs
    # ========================================================
    tab1, tab2 = st.tabs(
        [
            "🧪 Run Benchmarks",
            "📊 Results & Recommendations",
        ]
    )

    # ========================================================
    # TAB 1 - BENCHMARK TESTS
    # ========================================================
    with tab1:

        st.subheader("🚀 Benchmark Test Suite")

        if st.button("🚀 Run Full Performance Test Suite", type="primary"):

            with st.spinner("Running benchmarks..."):

                metrics = {}

                # ------------------------------------------------
                # Test 1: Top Videos
                # ------------------------------------------------
                start = time.time()

                df1 = top_10_most_viewed()

                metrics["Top Videos Query"] = round(
                    time.time() - start,
                    3,
                )

                # ------------------------------------------------
                # Test 2: Heavy Filter Query
                # ------------------------------------------------
                start = time.time()

                df2 = get_filtered_videos({}, 1000)

                metrics["Filtered Query (1K Rows)"] = round(
                    time.time() - start,
                    3,
                )

                # ------------------------------------------------
                # Test 3: Leaderboard
                # ------------------------------------------------
                start = time.time()

                df3 = get_leaderboard()

                metrics["Leaderboard Query"] = round(
                    time.time() - start,
                    3,
                )

                # ------------------------------------------------
                # Test 4: Channel Metrics
                # ------------------------------------------------
                start = time.time()

                session = get_session()

                query = text(
                    """
                    SELECT channel_uid
                    FROM channels
                    LIMIT 10
                    """
                )

                uids = [
                    row[0]
                    for row in session.execute(query).fetchall()
                ]

                session.close()

                df4 = get_channel_metrics(uids)

                metrics["Channel Metrics (10 Channels)"] = round(
                    time.time() - start,
                    3,
                )

                # ------------------------------------------------
                # Test 5: Engagement Rate
                # ------------------------------------------------
                start = time.time()

                df5 = engagement_rate()

                metrics["Engagement Rate Query"] = round(
                    time.time() - start,
                    3,
                )

                # Save metrics
                st.session_state.metrics = metrics

                st.success("✅ Benchmarks Complete!")

                st.rerun()

        st.markdown("---")

        st.info(
            """
            💡 **Cache Test Tip**

            Rerun the benchmark page again.
            Cached queries should execute in **< 0.1 seconds**.
            """
        )

    # ========================================================
    # TAB 2 - RESULTS & RECOMMENDATIONS
    # ========================================================
    with tab2:

        st.subheader("📊 Benchmark Results")

        if "metrics" in st.session_state:

            metrics_df = pd.DataFrame(
                list(st.session_state.metrics.items()),
                columns=["Test", "Time (seconds)"],
            )

            st.dataframe(
                metrics_df,
                use_container_width=True,
            )

        else:
            st.warning("⚠️ No benchmark results yet.")

        st.markdown("---")

        # ====================================================
        # Expected Performance
        # ====================================================
        st.subheader("✅ Expected Performance")

        st.json(
            {
                "Cold Query Load": "< 0.5 seconds",
                "Cache Hit": "< 0.05 seconds",
                "Dashboard Load": "< 2 seconds",
                "Concurrent Users": "20+ users",
                "Database Pooling": "Enabled",
            }
        )

        # ====================================================
        # Applied Optimizations
        # ====================================================
        st.subheader("🔧 Applied Optimizations")

        st.markdown(
            """
            ### Performance Enhancements

            ✅ **Database Indexes**
            - `view_count`
            - `channel_uid`
            - `published_at`

            ✅ **Query Caching**
            - `@st.cache_data(ttl=600)`

            ✅ **Connection Pooling**
            - 20 pooled DB connections

            ✅ **Lazy Loading**
            - Charts/tables load only when needed

            ✅ **LIMIT Clauses**
            - Avoids full table scans
            """
        )

        # ====================================================
        # Scale Testing
        # ====================================================
        st.subheader("📈 Scale Testing")

        if st.button("Test with 10K Filtered Results"):

            with st.spinner("Running scale test..."):

                start = time.time()

                df_large = get_filtered_videos(limit=10000)

                elapsed = round(time.time() - start, 2)

                st.metric(
                    "10K Filtered Query Time",
                    f"{elapsed} sec",
                )

                st.dataframe(
                    df_large.head(),
                    use_container_width=True,
                )

    # ========================================================
    # Footer
    # ========================================================
    st.markdown("---")

    st.success(
        """
        🎉 Task 17 COMPLETE

        Full performance suite with:
        - Query benchmarking
        - Database indexing
        - Cache testing
        - Scalability analysis
        """
    )

    st.balloons()


# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":

    
    run()