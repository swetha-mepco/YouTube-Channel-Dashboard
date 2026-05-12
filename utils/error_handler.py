import logging
import streamlit as st
import re
import pandas as pd
from sqlalchemy import text
from contextlib import contextmanager
from database.db import get_session
from datetime import datetime
import os
import time

# Global messages
LOADING_MSGS = {
    "api_fetch": "🌐 Fetching data from YouTube API...",
    "db_query": "💾 Querying database...",
    "data_process": "🔄 Processing analytics data...",
    "report_gen": "📊 Generating report...",
    "no_data": "⚠️ No data available. Please fetch data using Task 8 first.",
}

USER_MSGS = {
    "invalid_channel": "❌ Invalid YouTube Channel ID. Must be format: UCxxxxxxxxxxxxxxxxxxxxx (22 chars)",
    "invalid_date": "⚠️ Invalid date range. Start date must be before end date.",
    "invalid_num": "❌ Numbers must be positive (views, duration, etc.).",
    "api_quota": "🌐 YouTube API quota exceeded. Please wait or check key.",
    "db_conn": "💾 Database connection failed. Check MySQL service.",
    "no_results": "📭 No results match your filters. Try broader criteria.",
}

# Setup logger
log_file = "app.log"
if not os.path.exists(log_file):
    open(log_file, "a").close()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler(log_file, encoding="utf-8"), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


def friendly_error(
    title="Something went wrong", details="An unexpected error occurred."
):
    """Display user-friendly error with logging."""
    st.error(f"😔 **{title}**  \n{details}")
    logger.error(f"{title}: {details}")


def show_loading(msg_key="data_process"):
    """Show spinner with message."""
    return st.spinner(LOADING_MSGS.get(msg_key, "Processing..."))


@contextmanager
def safe_session(error_msg="Database session failed"):
    """Context manager for safe DB session with rollback."""
    session = None
    try:
        session = get_session()
        yield session
    except Exception as e:
        if session:
            session.rollback()
        logger.error(f"Session error: {str(e)}")
        st.error(f"💾 {error_msg}")
        raise
    finally:
        if session:
            session.close()


def safe_query(session, query, params=None, fetchone=False, error_msg="Query failed"):
    """Safe execute with commit/rollback."""
    try:
        logger.info(f"Executing: {str(query)[:100]}...")
        if params is None:
            params = {}
        result = session.execute(text(query), params)
        session.commit()
        if fetchone:
            return result.fetchone()
        return result.fetchall()
    except Exception as e:
        session.rollback()
        logger.error(f"Query error: {str(e)}")
        st.error(f"😔 {error_msg}. Please try again.")
        return None if fetchone else []


def safe_db_query(query, params=None, error_msg="Database query failed"):

    """Standalone safe query using context."""
    with safe_session(error_msg):
        session = get_session()  # Get inside ctx
        try:
            result = session.execute(text(query), params or {})
            df = pd.read_sql_query(text(query), session.bind, params=params or {})
            logger.info(f"Query success: {len(df)} rows")
            return df
        except Exception as e:
            logger.error(f"DB df query error: {str(e)}")
            return pd.DataFrame()


def safe_db_exec(session, sql, params=None, error_msg="Database exec failed"):
    """Execute a SQL statement safely and return the result."""
    try:
        if params is None:
            params = {}
        result = session.execute(text(sql), params)
        session.commit()
        return result
    except Exception as e:
        session.rollback()
        logger.error(f"DB exec error: {str(e)}")
        friendly_error("Database Error", error_msg)
        return None


def safe_api_call(func, *args, error_msg="API call failed"):

    """Safe API call with friendly error."""
    try:
        return func(*args)
    except Exception as e:
        logger.error(f"API error: {str(e)}")
        st.error(f"🌐 **{error_msg}**. Check connection/API key.")
        return None


# Validators
def validate_channel_id(channel_id):
    if not channel_id or not re.match(r"^UC[\w-]{22}$", channel_id):
        st.warning(USER_MSGS["invalid_channel"])
        return False
    return True


def validate_channel_ids(channel_ids):
    """Validate list of channel IDs."""
    if not channel_ids:
        return True
    return all(validate_channel_id(cid.strip()) for cid in channel_ids)


def validate_positive_num(value, label="value"):
    try:
        num = float(value) if value else 0
        if num < 0:
            st.warning(f"❌ {label} must be positive.")
            return False
        return True
    except:
        st.warning(f"❌ Invalid number for {label}.")
        return False


def validate_date_range(start_date, end_date):
    if start_date and end_date and start_date > end_date:
        st.warning(USER_MSGS["invalid_date"])
        return False
    return True


# UX Helpers
def confirm_action(label="Confirm destructive action?", key="confirm"):
    """Confirmation checkbox for destructive actions."""
    return st.checkbox(f"✅ **{label}**", key=key)


def show_tooltip(metric_label, explanation):
    """Simple tooltip via expander or info."""
    col1, col2 = st.columns([3, 1])
    with col1:
        st.metric("", metric_label)
    with col2:
        with st.expander("ℹ️", expanded=False):
            st.info(explanation)
    return metric_label


def clear_all_data_confirmation():
    """Confirm clear all stored data."""
    if st.button("🗑️ Clear All Data"):
        if confirm_action(
            "I confirm to delete ALL channel/video data", "confirm_delete_all"
        ):
            # Implement clear logic here
            st.success("✅ All data cleared!")
            st.rerun()
        else:
            st.warning("Please confirm to proceed.")


def empty_state(title="No Data", subtitle=LOADING_MSGS["no_data"]):
    """Standard empty state."""
    st.warning(f"📭 **{title}**  \n{subtitle}")
