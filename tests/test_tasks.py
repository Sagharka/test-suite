"""Tests for the Task CRUD API, following the Arrange / Act / Assert pattern."""

MILK = {"title": "Buy milk", "description": "Two bottles"}
HOMEWORK = {"title": "Do homework", "description": "Module 5"}


def test_create_task(client):
    # Arrange: MILK is the data to send

    # Act
    response = client.post("/tasks", json=MILK)

    # Assert
    assert response.status_code == 201
    task = response.json()
    assert task["title"] == MILK["title"]
    assert task["description"] == MILK["description"]
    assert "id" in task


def test_list_tasks(client):
    # Arrange
    client.post("/tasks", json=MILK)
    client.post("/tasks", json=HOMEWORK)

    # Act
    response = client.get("/tasks")

    # Assert
    assert response.status_code == 200
    tasks = response.json()
    assert isinstance(tasks, list)
    assert {task["title"] for task in tasks} == {MILK["title"], HOMEWORK["title"]}


def test_get_task_by_id(client):
    # Arrange: two tasks, so returning just any task is not enough
    client.post("/tasks", json=MILK)
    homework = client.post("/tasks", json=HOMEWORK).json()

    # Act
    response = client.get(f"/tasks/{homework['id']}")

    # Assert
    assert response.status_code == 200
    assert response.json()["id"] == homework["id"]
    assert response.json()["title"] == HOMEWORK["title"]


def test_get_nonexistent_task_returns_404(client):
    # Arrange: the database is empty, so no ID exists

    # Act
    response = client.get("/tasks/9999")

    # Assert
    assert response.status_code == 404


def test_patch_task(client):
    # Arrange
    task_id = client.post("/tasks", json=MILK).json()["id"]

    # Act: send only the title
    response = client.patch(f"/tasks/{task_id}", json={"title": "Buy bread"})

    # Assert: the title changed and the description did not
    assert response.status_code == 200
    saved = client.get(f"/tasks/{task_id}").json()
    assert saved["title"] == "Buy bread"
    assert saved["description"] == MILK["description"]


def test_delete_task(client):
    # Arrange
    task_id = client.post("/tasks", json=MILK).json()["id"]

    # Act
    response = client.delete(f"/tasks/{task_id}")

    # Assert: a follow-up GET proves that the task is gone
    assert response.status_code in (200, 204)  # both mean "deleted"
    assert client.get(f"/tasks/{task_id}").status_code == 404


def test_create_task_invalid_data_returns_422(client):
    # Arrange
    invalid_task = {**MILK, "title": ""}

    # Act
    response = client.post("/tasks", json=invalid_task)

    # Assert
    assert response.status_code == 422


def test_duplicate_task_title_returns_409(client):
    # Arrange
    client.post("/tasks", json=MILK)

    # Act: same title, different description
    response = client.post("/tasks", json={**HOMEWORK, "title": MILK["title"]})

    # Assert
    assert response.status_code == 409
