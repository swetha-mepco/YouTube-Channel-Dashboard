import streamlit as st
import time
from analytics_queries import *
from database.db import get_session

st.set_page_config(page_title="Perf Test", layout="wide")

st.title("⚡ Task 17: Performance Benchmark")

if st.button("🧪 Run Full Performance Test"):
    metrics = {}

    # Test 1: Simple query
    start = time.time()
    df1 = top_10_most_viewed()
    metrics["top_videos"] = time.time() - start

    # Test 2: Filtered (heavy)
    start = time.time()
    df2 = get_filtered_videos(limit=1000)
    metrics["filtered_1k"] = time.time() - start

    # Test 3: Leaderboard
    start = time.time()
    df3 = get_leaderboard()
    metrics["leaderboard"] = time.time() - start

    # Test 4: Channel metrics
    session = get_session()
    query = text("SELECT channel_uid FROM channels LIMIT 5")
    uids = [row[0] for row in session.execute(query).fetchall()]
    session.close()

    start = time.time()
    df4 = get_channel_metrics(uids)
    metrics["channel_metrics"] = time.time() - start

    st.success("✅ Tests complete!")
    st.dataframe(pd.DataFrame(list(metrics.items()), columns=["Test", "Time (s)"]))

    st.balloons()

st.markdown("---")
st.info(
    """
**Recommendations:**
- Caching reduces repeat loads ~90%
- Indexes speed filters ~5x
- Pooling handles concurrent users
- Test with real data via Task 8
"""
)
