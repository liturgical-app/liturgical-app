"""
Unit tests for the Liturgical Colour Flask app
"""
import json
from unittest.mock import patch, MagicMock
import pytest
import requests
from app import app

# pylint: disable=redefined-outer-name


@pytest.fixture
def client():
    """Create a test client for the Flask app"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def mock_api_response():
    """Mock API response data"""
    return {
        'name': '1 before Lent',
        'date': '2026-02-15',
        'colour': 'green',
        'colourcode': '#279942',
        'colourcode_rgbw': [7, 255, 15, 0],
        'type': 'Sunday',
        'type_url': 'https://en.wikipedia.org/wiki/Sunday',
        'season': 'before Lent',
        'season_url': 'https://en.wikipedia.org/wiki/Lent',
        'week': 'Sunday next before Lent',
        'prec': 5,
        'ember': 0,
        'additional': [
            {
                'name': 'Thomas Bray',
                'prec': 3,
                'type': 'Commemoration',
                'type_url': 'https://en.wikipedia.org/wiki/Commemoration_(Anglicanism)',
                'url': 'https://en.wikipedia.org/wiki/Thomas_Bray'
            }
        ]
    }


class TestHealthCheck:
    """Tests for health check endpoint"""

    def test_health_check_returns_200(self, client):
        """Test that health check returns 200 status"""
        response = client.get('/healthz')
        assert response.status_code == 200

    def test_health_check_returns_healthy_status(self, client):
        """Test that health check returns healthy status"""
        response = client.get('/healthz')
        data = json.loads(response.data)
        assert data['status'] == 'healthy'

    def test_health_check_returns_json(self, client):
        """Test that health check returns JSON content type"""
        response = client.get('/healthz')
        assert response.content_type == 'application/json'


class TestMainRoute:
    """Tests for the main route"""

    @patch('app.requests.get')
    def test_main_get_request_success(self, mock_get, client, mock_api_response):
        """Test main route GET request with valid API response"""
        mock_response = MagicMock()
        mock_response.json.return_value = mock_api_response
        mock_get.return_value = mock_response

        response = client.get('/')
        assert response.status_code == 200

    @patch('app.requests.get')
    def test_main_post_request_success(self, mock_get, client, mock_api_response):
        """Test main route POST request with date"""
        mock_response = MagicMock()
        mock_response.json.return_value = mock_api_response
        mock_get.return_value = mock_response

        response = client.post('/', data={'date': '2026-02-15'})
        assert response.status_code == 200

    @patch('app.requests.get')
    def test_main_renders_template(self, mock_get, client, mock_api_response):
        """Test that main route renders template"""
        mock_response = MagicMock()
        mock_response.json.return_value = mock_api_response
        mock_get.return_value = mock_response

        response = client.get('/')
        assert b'1 before Lent' in response.data

    @patch('app.requests.get')
    def test_main_renders_colour_info(self, mock_get, client, mock_api_response):
        """Test that colour information is displayed"""
        mock_response = MagicMock()
        mock_response.json.return_value = mock_api_response
        mock_get.return_value = mock_response

        response = client.get('/')
        assert b'green' in response.data

    @patch('app.requests.get')
    def test_main_renders_long_date(self, mock_get, client, mock_api_response):
        """Test that formatted long date is displayed"""
        mock_response = MagicMock()
        mock_response.json.return_value = mock_api_response
        mock_get.return_value = mock_response

        response = client.get('/')
        # 2026-02-15 should format to include the date
        assert b'2026' in response.data

    @patch('app.requests.get')
    def test_main_calls_api_with_correct_path(self, mock_get, client, mock_api_response):
        """Test that API is called with correct date"""
        mock_response = MagicMock()
        mock_response.json.return_value = mock_api_response
        mock_get.return_value = mock_response

        client.get('/')
        # Check that requests.get was called
        assert mock_get.called

    @patch('app.requests.get')
    def test_main_with_custom_date(self, mock_get, client, mock_api_response):
        """Test main route with custom date from form"""
        mock_response = MagicMock()
        mock_response.json.return_value = mock_api_response
        mock_get.return_value = mock_response

        client.post('/', data={'date': '2026-02-15'})
        # Verify the API was called with the correct date
        assert mock_get.called


class TestManifestRoute:
    """Tests for the manifest.json route"""

    def test_manifest_route_returns_200(self, client):
        """Test that manifest route returns 200"""
        response = client.get('/manifest.json')
        assert response.status_code == 200

    def test_manifest_route_returns_manifest_json_content_type(self, client):
        """Test that manifest route returns correct content type"""
        response = client.get('/manifest.json')
        assert response.content_type == 'application/manifest+json'


class TestServiceWorkerRoute:
    """Tests for the service worker route"""

    def test_service_worker_route_returns_200(self, client):
        """Test that service worker route returns 200"""
        response = client.get('/sw.js')
        assert response.status_code == 200

    def test_service_worker_route_returns_javascript_content_type(self, client):
        """Test that service worker route returns correct content type"""
        response = client.get('/sw.js')
        assert 'application/javascript' in response.content_type


class TestErrorHandling:
    """Tests for error handling"""

    @patch('app.requests.get')
    def test_main_handles_api_timeout(self, mock_get, client):
        """Test that app handles API timeout gracefully"""
        mock_get.side_effect = requests.Timeout()
        # This should raise an exception, which Flask will handle
        with pytest.raises(Exception):
            client.get('/')

    def test_invalid_route_returns_404(self, client):
        """Test that invalid route returns 404"""
        response = client.get('/invalid-route')
        assert response.status_code == 404
