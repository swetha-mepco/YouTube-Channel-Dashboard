import streamlit as st

st.set_page_config(page_title="Help & FAQ", layout="wide")

st.title("❓ Help & FAQ - YouTube Analytics Dashboard")
st.markdown("---")

tab1, tab2, tab3 = st.tabs(["📖 Usage Guide", "📊 Metric Explanations", "📱 Responsive Demo"])

with tab1:
    st.header("🚀 How to Use the Dashboard")
    
    st.markdown("""
    ### Step-by-Step Guide:
    1. **Task 8**: Enter YouTube Channel ID → Fetch & Store Data ✅
    2. **Task 11**: View Channel Overview with key metrics 📊
    3. **Task 12/13**: Explore visualizations (charts, trends) 📈
    4. **Task 14**: Search & Filter videos 🔍
    5. **Task 15**: Compare multiple channels ⚖️
    6. **Task 16**: Export reports (CSV, Excel, PDF) 📤
    
    ### Common Actions:
    | Action | Where | Notes |
    |--------|-------|-------|
    | Add data | Task 8 | Validates Channel ID automatically |
    | Filter data | Task 14 | Date range, views, engagement filters |
    | Clear filters | All pages | Confirm dialog prevents accidents |
    
    **Pro Tip**: Use sidebar for quick navigation!
    """)
    
    st.subheader("💡 Troubleshooting")
    col1, col2 = st.columns(2)
    with col1:
        st.info("**API Errors**")
        st.write("- Check `.env` YOUTUBE_API_KEY")
        st.write("- Quota exceeded? Wait 24h")
    with col2:
        st.info("**DB Errors**")
        st.write("- Ensure MySQL running")
        st.write("- Check app.log for details")

with tab2:
    st.header("📊 Key Metrics Explained")
    
    metrics = [
        ("Engagement Rate", "(Likes + Comments) / Views * 100  \n**Good**: >2% | **Excellent**: >5%"),
        ("Subscriber-to-View Ratio", "Total Views / Subscribers  \n**Healthy**: 10-50x | **Viral**: >100x"),
        ("Content Performance Score", "Weighted score (Views 40%, Likes 30%)  \n**Scale**: 0-100"),
        ("Avg Views/Video", "Average views across videos  \nBenchmark against industry"),
        ("View Distribution", "% videos by time period  \nPeak posting insights")
    ]
    
    for metric, explanation in metrics:
        col1, col2 = st.columns([4,1])
        with col1:
            st.subheader(metric)
        with col2:
            with st.expander("ℹ️"):
                st.info(explanation)
    
    st.info("Metrics now have tooltips/explainers throughout dashboard!")

with tab3:
    st.header("📱 Responsive Design")
    
    st.markdown("""
    **Optimized for all devices**:
    - Sidebar collapses mobile
    - Charts auto-resize
    - Columns stack
    - Tables horizontal scroll
    
    **Test**: F12 → Toggle device → iPhone view → Navigate pages
    """)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.success("✅ Desktop")
    with col2:
        st.success("✅ Tablet")
    with col3:
        st.success("✅ Mobile")

st.markdown("---")
st.markdown("*Task 18 UX Enhancements*")

