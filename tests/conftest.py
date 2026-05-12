import pytest
import pytest_mock
from unittest.mock import MagicMock
import responses


@pytest.fixture
def mock_api(mocker):
    """Mock YouTube API responses."""
    with responses.RequestsMock() as rsps:
        rsps.add(
            responses.GET,
            "https://youtube.googleapis.com/youtube/v3/channels",
            json={
                "items": [
                    {
                        "snippet": {"title": "Test Channel"},
                        "statistics": {"subscriberCount": "1000"},
                    }
                ]
            },
            status=200,
        )
        rsps.add(
            responses.GET,
            "https://youtube.googleapis.com/youtube/v3/search",
            json={"items": [{"id": {"videoId": "vid1"}}]},
            status=200,
        )
        yield rsps


@pytest.fixture
def mock_logger(mocker):
    """Mock logger."""
    return mocker.patch("utils.error_handler.logger")


@pytest.fixture
def mock_session(mocker):
    """Mock DB session."""
    session = MagicMock()
    session.query.return_value.filter_by.return_value.first.return_value = None
    session.execute.return_value.fetchone.return_value = (1000, 50, 100)
    return session
