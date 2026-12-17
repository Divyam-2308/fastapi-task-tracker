from fastapi.testclient import TestClient
from main import app, tasks

client = TestClient(app)


def setup_function():
    tasks.clear()


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_create_and_get_task():
    payload = {
        "task_id": 1,
        "title": "Write tests",
        "description": "Add pytest unit tests",
        "status": "pending",
    }
    res = client.post("/tasks", json=payload)
    assert res.status_code == 201
    assert res.json() == payload

    get_res = client.get("/tasks/1")
    assert get_res.status_code == 200
    assert get_res.json() == payload


def test_invalid_status_rejected():
    res = client.post(
        "/tasks",
        json={
            "task_id": 2,
            "title": "Invalid",
            "description": "Bad status",
            "status": "done",
        },
    )
    assert res.status_code == 422


def test_get_task_not_found():
    res = client.get("/tasks/999")
    assert res.status_code == 404


def test_filter_tasks_by_status():
    client.post(
        "/tasks",
        json={"task_id": 1, "title": "A", "description": "D1", "status": "pending"},
    )
    client.post(
        "/tasks",
        json={"task_id": 2, "title": "B", "description": "D2", "status": "completed"},
    )

    all_res = client.get("/tasks")
    assert all_res.status_code == 200
    assert len(all_res.json()) == 2

    filtered = client.get("/tasks?status=pending")
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1
    assert filtered.json()[0]["task_id"] == 1


def test_patch_task_status():
    client.post(
        "/tasks",
        json={"task_id": 1, "title": "A", "description": "D1", "status": "pending"},
    )
    patch_res = client.patch("/tasks/1/status", json={"status": "in_progress"})
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "in_progress"

    not_found = client.patch("/tasks/999/status", json={"status": "completed"})
    assert not_found.status_code == 404
