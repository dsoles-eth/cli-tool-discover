import pytest
from unittest.mock import patch, MagicMock, mock_open
from pathlib import Path
import json
import requests

import cli_update


@pytest.fixture
def mock_json_response():
    """Mock response object for successful API fetch."""
    response = MagicMock()
    response.status_code = 200
    response.text = '{"tools": [{"name": "tool1"}, {"name": "tool2"}]}'
    response.json.return_value = {"tools": [{"name": "tool1"}, {"name": "tool2"}]}
    return response


@pytest.fixture
def mock_pathlib():
    """Mock pathlib.Path methods for saving index."""
    with patch('pathlib.Path') as mock_path:
        mock_path_instance = MagicMock()
        mock_path.return_value = mock_path_instance
        yield mock_path_instance


@pytest.fixture
def temp_file_path():
    """Provide a temporary file path string for testing."""
    return "/tmp/test_index.json"


class TestCliUpdateFetch:
    """Tests for the fetch_resources function."""

    @patch('cli_update.requests.get')
    def test_fetch_resources_success(self, mock_get, mock_json_response):
        """Happy path: Successful fetch from API."""
        mock_get.return_value = mock_json_response
        result = cli_update.fetch_resources("https://example.com/api/index")
        
        mock_get.assert_called_once_with("https://example.com/api/index")
        assert isinstance(result, dict)
        assert result["tools"] is not None

    @patch('cli_update.requests.get')
    def test_fetch_resources_timeout(self, mock_get):
        """Error case: Network timeout raises exception."""
        mock_get.side_effect = requests.exceptions.Timeout()
        
        with pytest.raises(requests.exceptions.Timeout):
            cli_update.fetch_resources("https://example.com/api/index")
        mock_get.assert_called_once()

    @patch('cli_update.requests.get')
    def test_fetch_resources_non_200_status(self, mock_get):
        """Error case: API returns non-200 status code."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response
        
        with pytest.raises(requests.exceptions.HTTPError):
            cli_update.fetch_resources("https://example.com/api/index")


class TestCliUpdatePersistence:
    """Tests for the persist_index function."""

    @patch('pathlib.Path')
    @patch('json.dump')
    def test_persist_index_success(self, mock_dump, mock_path, temp_file_path):
        """Happy path: Successful save to file."""
        mock_file = mock_open()
        mock_path.return_value.open = mock_file
        mock_path.return_value.parent.exists.return_value = True
        
        data = {"tools": [{"name": "tool1"}]}
        result = cli_update.persist_index(data, temp_file_path)
        
        mock_dump.assert_called_once_with(data, mock_file())
        assert result is None

    @patch('pathlib.Path')
    @patch('json.dump')
    def test_persist_index_missing_directory(self, mock_dump, mock_path, temp_file_path):
        """Error case: Directory does not exist, ensures creation."""
        mock_file = mock_open()
        mock_path_instance = MagicMock()
        mock_path.return_value = mock_path_instance
        mock_path.return_value.open = mock_file
        mock_path.return_value.parent.exists.return_value = False
        mock_path.return_value.parent.mkdir.return_value = None
        
        data = {"tools": []}
        cli_update.persist_index(data, temp_file_path)
        
        mock_path.return_value.parent.mkdir.assert_called_once()
        mock_dump.assert_called_once()

    @patch('pathlib.Path')
    @patch('json.dump')
    def test_persist_index_permission_denied(self, mock_dump, mock_path, temp_file_path):
        """Error case: Permission denied when writing."""
        mock_path_instance = MagicMock()
        mock_path.return_value = mock_path_instance
        mock_path.return_value.open.side