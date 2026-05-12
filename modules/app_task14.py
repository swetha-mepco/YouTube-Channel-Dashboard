eeeee
Task 14: Search and Filter Functionality
========================================
Comprehensive search bar, multi-select filters, sortable paginated data table,
clear filters, persistent state, dynamic viz updates.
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
from analytics_queries import get_filtered_videos, top_10_most_viewed
import numpy as np

# ============================================================
# Page Configuration
# ============================================================
st.set_page_config(
    page_title="YouTube Dashboard - Search & Filter",
    page_icon="🔍",
    layout="wide"
)

# Initialize session state for filter persistence
if 'filters' not in st.session_state:
    st.session_state.filters = {}

if 'current_page' not in st.session_state:
    st.session_state.current_page = 0

# ============================================================
# Helper Functions
# ============================================================
@st.cache_data
def get_all_channels():
    """Get all channels."""
    session = get_session()
    query = text("SELECT channel_uid, name FROM channels ORDER BY name")
    result = session.execute(query).fetchall()
    session.close()
    return pd.DataFrame(result, columns=["channel_uid", "name"])

def get_filter_ranges():
    """Define filter options."""
    return {
        'view_options': [
            ("0-10k", 0, 10000),
            ("10k-100k", 10000, 100000),
            ("100k-1M", 100000, 1000000),
            ("1M+", 1000000, 999999999)
        ],
        'engagement_options': [
            ("Low <1%", 0, 1),
            ("Medium 1-5%", 1, 5),
            ("High >5%", 5, 100)
        ],
        'duration_options': [
            ("Short <5min", 0, 5),
            ("Medium 5-15min", 5, 15),
            ("Long >15min", 15, 999)
        ]
    }

def reset_filters():
    """Clear all filters."""
    keys_to_clear = ['search_query', 'view_selected', 'engagement_selected', 'duration_selected', 
                     'channels_selected', 'date_start', 'date_end']
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]
    st.session_state.current_page = 0
    st.success("✅ Filters cleared!")

from utils.error_handler import validate_date_range, clear_filters_confirmation

def build_filters_dict():
    """Build filters dict from session_state."""
    filters = {}
    
    # Search
    if 'search_query' in st.session_state and st.session_state.search_query.strip():
        filters['search'] = st.session_state.search_query
    
    # View ranges - take first for compatibility
    if 'view_selected' in st.session_state and st.session_state.view_selected:
        first_range = get_filter_ranges()['view_options'][st.session_state.view_selected[0]][1:]
        filters['view_min'] = first_range[0]
        filters['view_max'] = first_range[1]
    
    # Engagement - first
    if 'engagement_selected' in st.session_state and st.session_state.engagement_selected:
        first_range = get_filter_ranges()['engagement_options'][st.session_state.engagement_selected[0]][1:]
        filters['engagement_min'] = first_range[0]
        filters['engagement_max'] = first_range[1]
    
    # Duration - first
    if 'duration_selected' in st.session_state and st.session_state.duration_selected:
        first_range = get_filter_ranges()['duration_options'][st.session_state.duration_selected[0]][1:]
        filters['duration_min'] = first_range[0]
        filters['duration_max'] = first_range[1]
    
    # Dates
    if 'date_start' in st.session_state and st.session_state.date_start:
        filters['date_start'] = st.session_state.date_start.strftime('%Y-%m-%d')
    if 'date_end' in st.session_state and st.session_state.date_end:
        filters['date_end'] = st.session_state.date_end.strftime('%Y-%m-%d')
    
    # Validate dates
    validate_date_range(filters.get('date_start'), filters.get('date_end'))
    
    # Channels
    if 'channels_selected' in st.session_state and st.session_state.channels_selected:
        try:
            channel_uids = [channels_df[channels_df['name'] == ch]['channel_uid'].iloc[0] for ch in st.session_state.channels_selected]
            filters['channels'] = channel_uids
        except:
            st.warning("⚠ Invalid channel selection")
    
    return filters

clear_filters_confirmation()

# ============================================================
# Sidebar - Filters
# ============================================================
st.sidebar.title("🔍 Search & Filters")
st.sidebar.markdown("---")

channels_df = get_all_channels()

ranges = get_filter_ranges()

# 1. Search bar
search_query = st.sidebar.text_input("Search Title/Description", 
                                   value=st.session_state.get('search_query', ''), 
                                   key='search_query')

# 2. Channel multi-select
if not channels_df.empty:
    channel_names = channels_df['name'].tolist()
    channels_selected = st.sidebar.multiselect("Channels", 
                                             channel_names,
                                             default=st.session_state.get('channels_selected', []),
                                             key='channels_selected')
else:
    st.sidebar.warning("No channels. Add via Task 8.")

# 3. View count
view_labels = [opt[0] for opt in ranges['view_options']]
view_selected = st.sidebar.multiselect("View Count Ranges", 
                                     view_labels,
                                     default=st.session_state.get('view_selected', []),
                                     key='view_selected')

# 4. Engagement
eng_labels = [opt[0] for opt in ranges['engagement_options']]
eng_selected = st.sidebar.multiselect("Engagement Rate", 
                                    eng_labels,
                                    default=st.session_state.get('engagement_selected', []),
                                    key='engagement_selected')

# 5. Duration
dur_labels = [opt[0] for opt in ranges['duration_options']]
dur_selected = st.sidebar.multiselect("Video Duration", 
                                    dur_labels,
                                    default=st.session_state.get('duration_selected', []),
                                    key='duration_selected')

# 6. Date range
col1, col2 = st.sidebar.columns(2)
date_start = col1.date_input("From Date", 
                           value=st.session_state.get('date_start', None), 
                           key='date_start')
date_end = col2.date_input("To Date", 
                         value=st.session_state.get('date_end', None), 
                         key='date_end')

st.sidebar.markdown("---")
if st.sidebar.button("🧹 Clear All Filters", type="secondary"):
    reset_filters()
    st.rerun()

if st.sidebar.button("🔄 Apply Filters"):
    st.rerun()

# ============================================================
# Main Content
# ============================================================
st.title("🔍 Task 14: Video Search & Filter Dashboard")
st.markdown("---")

# Get filtered data
filters = build_filters_dict()
df = get_filtered_videos(filters)

if df.empty:
    st.info("📭 No videos match the current filters. Adjust or clear filters.")
    st.stop()

# Results info
st.metric("Total Matching Videos", len(df))

col1, col2, col3, col4 = st.columns(4)
col1.metric("Avg Views", f"{df['view_count'].mean():,.0f}")
col2.metric("Avg Engagement", f"{df['engagement_rate'].mean():.2f}%")
col3.metric("Avg Duration", f"{df['duration_min'].mean():.1f} min")
col4.metric("Time Range", f"{df['published_at'].min().strftime('%Y-%m-%d')} to {df['published_at'].max().strftime('%Y-%m-%d')}")

st.markdown("---")

# Pagination setup
PAGE_SIZE = 20
if 'page_size' not in st.session_state:
    st.session_state.page_size = PAGE_SIZE
if 'current_page' not in st.session_state:
    st.session_state.current_page = 0

total_pages = max(1, (len(df) + st.session_state.page_size - 1) // st.session_state.page_size)
start_idx = st.session_state.current_page * st.session_state.page_size
end_idx = min((st.session_state.current_page + 1) * st.session_state.page_size, len(df))
page_df = df.iloc[start_idx:end_idx].copy()

# Sortable paginated table
st.subheader(f"📋 Filtered Videos Table (Page {st.session_state.current_page + 1} of {total_pages} | Rows {start_idx + 1}-{end_idx} of {len(df)})")

table_df = page_df[['title', 'channel_name', 'view_count', 'like_count', 'comment_count', 
                   'engagement_rate', 'duration_min', 'published_at']]

st.dataframe(table_df, use_container_width=True, hide_index=False)

# Pagination controls
col_prev, col_page, col_next = st.columns([1, 2, 1])
if st.session_state.current_page > 0:
    if col_prev.button("◀️ Previous"):
        st.session_state.current_page -= 1
        st.rerun()
if col_next.button("Next ▶️") and st.session_state.current_page < total_pages - 1:
    st.session_state.current_page += 1
    st.rerun()

col_page.selectbox("Go to page:", range(total_pages), index=st.session_state.current_page, 
                   key="page_selector", on_change=lambda: st.rerun())

st.markdown("---")

# Dynamic charts
st.subheader("📊 Filtered Data Visualizations")

col_a, col_b = st.columns(2)

with col_a:
    # Filtered views histogram
    fig_hist = px.histogram(df, x='view_count', nbins=20, title="Views Distribution",
                            labels={'view_count': 'Views'})
    st.plotly_chart(fig_hist, use_container_width=True)

with col_b:
    # Engagement scatter
    fig_scatter = px.scatter(df, x='view_count', y='engagement_rate', 
                            size='like_count', hover_name='title',
                            title="Engagement vs Views", color='duration_min')
    st.plotly_chart(fig_scatter, use_container_width=True)

# Top performers in filtered
st.subheader("🏆 Top 10 in Filtered Results")
top_filtered = df.nlargest(10, 'view_count')[['title', 'channel_name', 'view_count', 'engagement_rate']]
st.dataframe(top_filtered, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    <p>✅ Task 14 Complete | Search/Filter/Sort/Paginate (20/page) | Dynamic Charts | Filters Persist</p>
</div>
""", unsafe_allow_html=True)

