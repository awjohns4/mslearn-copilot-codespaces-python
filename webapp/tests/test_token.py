import pytest
from fastapi.testclient import TestClient

from webapp.main import app
from webapp.routers.token import get_token_service
from webapp.services.token_service import TokenService


@pytest.fixture
def client():
    return TestClient(app)


class TestPing:
    def test_returns_ok(self, client):
        response = client.get('/ping')
        assert response.status_code == 200
        assert response.json() == {'status': 'ok'}


class TestGenerate:
    def test_default_pagination(self, client):
        response = client.post('/generate', json={})
        assert response.status_code == 200
        data = response.json()
        assert len(data['items']) == 10
        assert data['metadata'] == {
            'total': 100,
            'page': 1,
            'page_size': 10,
            'total_pages': 10,
        }
        assert all(len(item) == 20 for item in data['items'])

    def test_custom_page_and_page_size(self, client):
        response = client.post('/generate?page=2&page_size=15', json={'length': 10})
        assert response.status_code == 200
        data = response.json()
        assert len(data['items']) == 15
        assert data['metadata'] == {
            'total': 100,
            'page': 2,
            'page_size': 15,
            'total_pages': 7,
        }
        assert all(len(item) == 10 for item in data['items'])

    def test_last_page_has_remaining_items(self, client):
        response = client.post('/generate?page=7&page_size=15', json={})
        assert response.status_code == 200
        data = response.json()
        assert len(data['items']) == 10
        assert data['metadata'] == {
            'total': 100,
            'page': 7,
            'page_size': 15,
            'total_pages': 7,
        }

    @pytest.mark.parametrize(
        'query',
        ['page=0', 'page_size=0'],
    )
    def test_validation_errors_for_invalid_query_values(self, client, query):
        response = client.post(f'/generate?{query}', json={})
        assert response.status_code == 422

    def test_rejects_page_beyond_total_pages(self, client):
        response = client.post('/generate?page=11&page_size=10', json={})
        assert response.status_code == 422
        assert 'less than or equal to 10' in str(response.json()['detail'])

    def test_mocked_service(self, client, mocker):
        mock_service = mocker.MagicMock(spec=TokenService)
        mock_service.generate.return_value = 'mocked-token-value!'
        app.dependency_overrides[get_token_service] = lambda: mock_service

        response = client.post('/generate?page=2&page_size=3', json={'length': 20})

        assert response.status_code == 200
        data = response.json()
        assert data['items'] == ['mocked-token-value!'] * 3
        mock_service.generate.assert_called_with(20)
        assert mock_service.generate.call_count == 3

        app.dependency_overrides.clear()


class TestOpenApi:
    def test_generate_route_includes_pagination_contract(self, client):
        response = client.get('/openapi.json')
        assert response.status_code == 200
        spec = response.json()
        generate_operation = spec['paths']['/generate']['post']

        parameter_names = [parameter['name'] for parameter in generate_operation['parameters']]
        assert 'page' in parameter_names
        assert 'page_size' in parameter_names

        response_schema = generate_operation['responses']['200']['content']['application/json']['schema']
        assert response_schema['$ref'].endswith('/PaginatedResponse')

        paginated_schema = spec['components']['schemas']['PaginatedResponse']
        metadata_schema = spec['components']['schemas']['PaginationMetadata']

        assert paginated_schema['properties']['items']['type'] == 'array'
        assert paginated_schema['properties']['metadata']['$ref'].endswith('/PaginationMetadata')
        assert {'total', 'page', 'page_size', 'total_pages'} <= set(metadata_schema['properties'].keys())
