import pytest
from uuid import uuid4
from fastapi.testclient import TestClient

from webapp.main import app
from webapp.routers.user import get_user_service
from webapp.services.user_service import UserService


@pytest.fixture
def client():
    """Each test gets a fresh in-memory UserService."""
    service = UserService()
    app.dependency_overrides[get_user_service] = lambda: service
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def created_user(client):
    response = client.post('/users', json={'username': 'alice', 'email': 'alice@example.com'})
    assert response.status_code == 201
    return response.json()


class TestCreateUser:
    def test_creates_user(self, client):
        response = client.post('/users', json={'username': 'bob', 'email': 'bob@example.com'})
        assert response.status_code == 201
        data = response.json()
        assert data['username'] == 'bob'
        assert data['email'] == 'bob@example.com'
        assert 'id' in data

    def test_invalid_email_rejected(self, client):
        response = client.post('/users', json={'username': 'bob', 'email': 'not-an-email'})
        assert response.status_code == 422


class TestListUsers:
    def test_empty_list(self, client):
        response = client.get('/users')
        assert response.status_code == 200
        assert response.json() == []

    def test_returns_created_users(self, client, created_user):
        response = client.get('/users')
        assert response.status_code == 200
        assert len(response.json()) == 1


class TestGetUser:
    def test_get_existing_user(self, client, created_user):
        user_id = created_user['id']
        response = client.get(f'/users/{user_id}')
        assert response.status_code == 200
        assert response.json()['id'] == user_id

    def test_get_nonexistent_user_returns_404(self, client):
        response = client.get(f'/users/{uuid4()}')
        assert response.status_code == 404


class TestUpdateUser:
    def test_updates_username(self, client, created_user):
        user_id = created_user['id']
        response = client.put(f'/users/{user_id}', json={'username': 'alice2'})
        assert response.status_code == 200
        assert response.json()['username'] == 'alice2'
        assert response.json()['email'] == created_user['email']

    def test_update_nonexistent_user_returns_404(self, client):
        response = client.put(f'/users/{uuid4()}', json={'username': 'ghost'})
        assert response.status_code == 404

    def test_mocked_update(self, client, created_user, mocker):
        service = app.dependency_overrides[get_user_service]()
        spy = mocker.spy(service, 'update')
        user_id = created_user['id']

        client.put(f'/users/{user_id}', json={'username': 'spied'})

        spy.assert_called_once()


class TestDeleteUser:
    def test_deletes_user(self, client, created_user):
        user_id = created_user['id']
        response = client.delete(f'/users/{user_id}')
        assert response.status_code == 204

        response = client.get(f'/users/{user_id}')
        assert response.status_code == 404

    def test_delete_nonexistent_user_returns_404(self, client):
        response = client.delete(f'/users/{uuid4()}')
        assert response.status_code == 404
