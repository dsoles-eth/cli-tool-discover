import pytest
from unittest.mock import patch, MagicMock, PropertyMock
import cli_help


@pytest.fixture
def mock_tool_list():
    return ["find", "grep", "awk"]


@pytest.fixture
def mock_help_content():
    return {
        "tool": "find",
        "usage": "find [path] [expression]",
        "flags": ["-name", "-type", "-mtime"]
    }


@pytest.fixture
def mock_api_response():
    return {
        "status": "active",
        "version": "1.0.4",
        "documentation_url": "http://example.com/docs"
    }


@pytest.fixture
def mocked_requests():
    with patch.object(cli_help, "requests") as mock_requests:
        yield mock_requests


class TestListTools:
    @patch("cli_help._fetch_local_db", return_value=["tool_a", "tool_b"])
    def test_list_tools_success(self, mock_fetch, mock_tool_list):
        """Test that list_tools returns a valid list of tool names."""
        with patch("cli_help.is_tool_registered", return_value=True):
            result = cli_help.list_tools()
            assert isinstance(result, list)
            assert len(result) == 2

    @patch("cli_help._fetch_local_db", return_value=[])
    def test_list_tools_empty(self, mock_fetch):
        """Test that list_tools handles cases with no registered tools."""
        result = cli_help.list_tools()
        assert result == []

    @patch("cli_help._fetch_local_db", side_effect=IOError("Disk full"))
    def test_list_tools_error_handling(self, mock_fetch):
        """Test error handling when local database is inaccessible."""
        with pytest.raises(IOError):
            cli_help.list_tools()


class TestGetHelpInfo:
    @patch("cli_help._load_tool_metadata", return_value={"desc": "Search files"})
    def test_get_help_info_valid(self, mock_load):
        """Test retrieving help info for a valid tool."""
        result = cli_help.get_tool_help("ls")
        assert "desc" in result
        assert result["desc"] == "Search files"

    @patch("cli_help._load_tool_metadata", side_effect=KeyError("tool_not_found"))
    def test_get_help_info_missing_tool(self, mock_load):
        """Test behavior when requested tool does not exist."""
        with pytest.raises(KeyError):
            cli_help.get_tool_help("non_existent_tool")

    @patch("cli_help._load_tool_metadata", return_value=None)
    def test_get_help_info_null_response(self, mock_load):
        """Test handling of null or invalid tool metadata."""
        with pytest.raises(TypeError):
            cli_help.get_tool_help("bad_tool")


class TestFetchRemoteDocumentation:
    @patch("cli_help.requests.get")
    def test_fetch_remote_docs_success(self, mock_get, mock_api_response):
        """Test successful fetch of remote documentation via API."""
        mock_response = MagicMock()
        mock_response.json.return_value = mock_api_response
        mock_get.return_value = mock_response
        result = cli_help.fetch_remote_docs("http://docs.example.com")
        assert result == mock_api_response

    @patch("cli_help.requests.get")
    def test_fetch_remote_docs_timeout(self, mock_get, mock_api_response):
        """Test handling of network timeouts during API call."""
        mock_get.side_effect = Exception("Timeout")
        with pytest.raises(Exception):
            cli_help.fetch_remote_docs("http://docs.example.com")

    @patch("cli_help.requests.get")
    def test_fetch_remote_docs_invalid_status(self, mock_get, mock_api_response):
        """Test handling of non-200 HTTP status codes."""
        mock_response = MagicMock()
        mock_response.status_code = 503
        mock_get.return_value = mock_response
        with pytest.raises(IOError):
            cli_help.fetch_remote