import pytest
from unittest.mock import patch, MagicMock
import cli_searcher
import requests

@pytest.fixture
def sample_tool_data():
    return [
        {"name": "git", "description": "Version control system", "category": "dev"},
        {"name": "python", "description": "Programming language", "category": "lang"},
        {"name": "docker", "description": "Containerization tool", "category": "dev"},
        {"name": "linux", "description": "Operating system", "category": "os"}
    ]

@pytest.fixture
def empty_tool_data():
    return []

class TestSearchTools:
    
    @pytest.mark.parametrize("query, expected_count", [
        ("git", 1),
        ("python", 1),
        ("os", 1),
        ("nonexistent", 0)
    ])
    def test_search_exact_and_partial_match(self, sample_tool_data, query, expected_count):
        results = cli_searcher.search_tools(query, sample_tool_data)
        assert len(results) == expected_count
        
        if expected_count > 0:
            assert isinstance(results, list)
            assert all("name" in item for item in results)

    def test_search_case_insensitive(self, sample_tool_data):
        results_upper = cli_searcher.search_tools("GIT", sample_tool_data)
        results_lower = cli_searcher.search_tools("git", sample_tool_data)
        assert len(results_upper) == len(results_lower)
        assert results_upper[0]["name"] == results_lower[0]["name"]

    def test_search_empty_query(self, sample_tool_data):
        results = cli_searcher.search_tools("", sample_tool_data)
        assert len(results) == len(sample_tool_data)

    def test_search_invalid_input_type(self):
        with pytest.raises(TypeError):
            cli_searcher.search_tools(12345, [])

class TestFilterTools:

    @pytest.mark.parametrize("category, expected_count", [
        ("dev", 2),
        ("lang", 1),
        ("os", 1),
        ("unknown", 0)
    ])
    def test_filter_by_category(self, sample_tool_data, category, expected_count):
        results = cli_searcher.filter_tools(sample_tool_data, category=category)
        assert len(results) == expected_count
        for item in results:
            assert item.get("category") == category

    def test_filter_by_multiple_criteria(self, sample_tool_data):
        results = cli_searcher.filter_tools(sample_tool_data, category="dev", name="docker")
        assert len(results) == 1
        assert results[0]["name"] == "docker"

    def test_filter_no_matches(self, sample_tool_data):
        results = cli_searcher.filter_tools(sample_tool_data, category="marketing")
        assert len(results) == 0

class TestLoadExternalData:

    @patch('cli_searcher.requests.get')
    def test_fetch_remote_data_success(self, mock_get, sample_tool_data):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [{"name": "api_tool", "description": "Remote"}]
        mock_get.return_value = mock_response

        results = cli_searcher.fetch_remote_data("https://api.example.com/tools")
        
        mock_get.assert_called_once_with("https://api.example.com/tools")
        assert len(results) == 1
        assert results[0]["name"] == "api_tool"

    @patch('cli_searcher.requests.get')
    def test_fetch_remote_data_http_error(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.raise_for_status.side_effect = requests.HTTPError("Server Error")
        mock_get.return_value = mock_response

        with pytest.raises(requests.HTTPError):
            cli_searcher.fetch_remote_data("https://api.example.com/error")

    @patch('cli_searcher.requests.get')
    def test_fetch_remote_data_timeout(self, mock_get):
        mock_get.side_effect = requests.Timeout("Request timed out")
        
        with pytest.raises(requests.Timeout):
            cli_searcher.fetch_remote_data("https://api.example.com/slow")

    def test_fetch_invalid_url_format(self):
        with pytest.raises(ValueError):
            cli_searcher.fetch_remote_data("")

class TestEdgeCases:

    def test_search_with_none_data(self):
        with pytest.raises(ValueError):
            cli_searcher.search_tools("test", None)

    def test_search_whitespace_query(self, sample_tool_data):
        results = cli_searcher.search_tools("   ", sample_tool_data)
        assert len(results) == 0

    @patch('cli_searcher.requests.get')
    def test_fetch_data_empty_json_response(self, mock_get, empty_tool_data):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = []
        mock_get.return_value = mock_response
        
        results = cli_searcher.fetch_remote_data("https://api.example.com/empty")
        assert isinstance(results, list)
        assert len(results) == 0

    def test_search_performance_with_large_dataset(self, sample_tool_data):
        large_dataset = sample_tool_data * 100
        start_time = pytest.importorskip("time").time()
        cli_searcher.search_tools("git", large_dataset)
        end_time = pytest.importorskip("time").time()
        assert end_time - start_time < 1.0

    def test_filter_non_dict_items(self, sample_tool_data):
        mixed_data = [{"name": "valid"}] + ["invalid"]
        with pytest.raises(TypeError):
            cli_searcher.filter_tools(mixed_data, category="dev")