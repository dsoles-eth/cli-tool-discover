import pytest
import cli_exporter
import unittest.mock as mock
from unittest.mock import patch, MagicMock, PropertyMock

# Fixtures for test data
@pytest.fixture
def mock_tool_data():
    return [
        {
            "name": "tool-alpha",
            "version": "1.0.0",
            "description": "First tool",
            "category": "utility"
        },
        {
            "name": "tool-beta",
            "version": "2.1.0",
            "description": "Second tool",
            "category": "network"
        }
    ]

@pytest.fixture
def mock_requests_response():
    """Simulates a successful requests.get response."""
    response = MagicMock()
    response.status_code = 200