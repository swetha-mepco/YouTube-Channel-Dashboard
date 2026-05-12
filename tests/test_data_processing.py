import pytest
from unittest.mock import MagicMock
import responses
from data_processing.youtube_api import get_channel_data
from data_processing.metrics_calculator import (
    calculate_engagement_rate,
    get_channel_metrics,
)
from utils.error_handler import logger


def test_get_channel_data_success(mock_api):
    result = get_channel_data("test_channel")
    assert not result.empty
    assert "name" in result.columns


def test_get_channel_data_fail(mock_api, mocker):
    mocker.patch("utils.error_handler.safe_api_call", return_value=None)
    result = get_channel_data("invalid")
    assert result.empty


def test_engagement_rate_zero_views():
    df = pd.DataFrame(
        {"view_count": [0, 10], "like_count": [5, 2], "comment_count": [1, 3]}
    )
    result = calculate_engagement_rate(df)
    assert result["engagement_rate"].iloc[0] == 0


def test_engagement_rate_normal():
    df = pd.DataFrame(
        {"view_count": [100, 200], "like_count": [10, 20], "comment_count": [5, 10]}
    )
    result = calculate_engagement_rate(df)
    assert result["engagement_rate"].iloc[0] == 15  # (10+5)/100 * 100


def test_get_channel_metrics_empty(mock_logger):
    # Mock safe_db_query to return empty
    with pytest.raises(Exception):  # or mock
        get_channel_metrics()
