import pytest
from utils.error_handler import (
    validate_channel_id,
    validate_date_range,
    validate_positive_num,
    safe_api_call,
    friendly_error,
)


def test_validate_channel_id_valid():
    assert validate_channel_id("UCxxxxxxxxxxxxxxxxxxxxx") is True


def test_validate_channel_id_invalid():
    assert validate_channel_id("invalid") is False
    assert validate_channel_id("") is False


def test_validate_date_range():
    assert validate_date_range("2023-01-01", "2023-12-31") is True
    assert validate_date_range("2023-12-31", "2023-01-01") is False


def test_validate_positive_num():
    assert validate_positive_num("100") is True
    assert validate_positive_num("-10") is False
    assert validate_positive_num("abc") is False
    assert validate_positive_num("0") is True  # Allow zero


def test_safe_api_call_success(mocker):
    def func():
        return "success"

    result = safe_api_call(func)
    assert result == "success"


def test_safe_api_call_fail(mocker):
    def func():
        raise ValueError("test")

    result = safe_api_call(func, error_msg="Test fail")
    assert result is None
