import pytest
from app import app, tasks


@pytest.fixture(autouse=True)
def clear_tasks():
    """Reset tasks list before every test"""
    tasks.clear()
    import app as app_module
    app_module.task_counter = 1
    yield


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


# --- Health check ---

def test_health(client):
    res = client.get('/health')
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"


# --- GET /tasks ---

def test_get_tasks_empty(client):
    res = client.get('/tasks')
    assert res.status_code == 200
    assert res.get_json() == []


def test_get_tasks_returns_all(client):
    client.post('/tasks', json={"title": "Task A"})
    client.post('/tasks', json={"title": "Task B"})
    res = client.get('/tasks')
    assert len(res.get_json()) == 2


# --- POST /tasks ---

def test_add_task_success(client):
    res = client.post('/tasks', json={"title": "Buy milk"})
    assert res.status_code == 201
    data = res.get_json()
    assert data["title"] == "Buy milk"
    assert data["done"] is False
    assert data["id"] == 1


def test_add_task_missing_title(client):
    res = client.post('/tasks', json={})
    assert res.status_code == 400
    assert "error" in res.get_json()


# --- GET /tasks/<id> ---

def test_get_single_task(client):
    client.post('/tasks', json={"title": "Read book"})
    res = client.get('/tasks/1')
    assert res.status_code == 200
    assert res.get_json()["title"] == "Read book"


def test_get_task_not_found(client):
    res = client.get('/tasks/999')
    assert res.status_code == 404


# --- PUT /tasks/<id> ---

def test_update_task_title(client):
    client.post('/tasks', json={"title": "Old title"})
    res = client.put('/tasks/1', json={"title": "New title"})
    assert res.status_code == 200
    assert res.get_json()["title"] == "New title"


def test_mark_task_done(client):
    client.post('/tasks', json={"title": "Exercise"})
    res = client.put('/tasks/1', json={"done": True})
    assert res.status_code == 200
    assert res.get_json()["done"] is True


def test_update_task_not_found(client):
    res = client.put('/tasks/999', json={"title": "Ghost"})
    assert res.status_code == 404


# --- DELETE /tasks/<id> ---

def test_delete_task(client):
    client.post('/tasks', json={"title": "Delete me"})
    res = client.delete('/tasks/1')
    assert res.status_code == 200
    assert len(client.get('/tasks').get_json()) == 0


def test_delete_task_not_found(client):
    res = client.delete('/tasks/999')
    assert res.status_code == 404
