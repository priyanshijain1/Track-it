from datetime import date, timedelta
from app.models import Habit

def create_habit(client, headers, name="Reading"):
    response = client.post(
        "/habits",
        headers=headers,
        json={"name": name},
    )
    assert response.status_code == 201
    return response.json()


def test_create_checkin(client, auth_headers):
    habit = create_habit(client, auth_headers)
    response = client.post(
        f"/habits/{habit['id']}/check-ins",
        headers=auth_headers,
        json={
            "log_date": date.today().isoformat(),
            "completed": True,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["habit_id"] == habit["id"]
    assert data["completed"] is True
    assert data["log_date"] == date.today().isoformat()


def test_create_checkin_with_default_values(client, auth_headers):
    habit = create_habit(client, auth_headers)
    response = client.post(
        f"/habits/{habit['id']}/check-ins",
        headers=auth_headers,
        json={},
    )
    assert response.status_code == 201
    assert response.json()["completed"] is True
    assert response.json()["log_date"] == date.today().isoformat()


def test_duplicate_checkin_updates_existing_record(
    client,
    auth_headers,
):
    habit = create_habit(client, auth_headers)
    log_date = date.today().isoformat()
    first_response = client.post(
        f"/habits/{habit['id']}/check-ins",
        headers=auth_headers,
        json={
            "log_date": log_date,
            "completed": True,
        },
    )

    second_response = client.post(
        f"/habits/{habit['id']}/check-ins",
        headers=auth_headers,
        json={
            "log_date": log_date,
            "completed": False,
        },
    )
    assert first_response.status_code == 201
    assert second_response.status_code == 200
    first_data = first_response.json()
    second_data = second_response.json()
    assert first_data["id"] == second_data["id"]
    assert second_data["completed"] is False


def test_future_checkin_is_rejected(client, auth_headers):
    habit = create_habit(client, auth_headers)

    future_date = date.today() + timedelta(days=1)

    response = client.post(
        f"/habits/{habit['id']}/check-ins",
        headers=auth_headers,
        json={
            "log_date": future_date.isoformat(),
            "completed": True,
        },
    )

    assert response.status_code == 400


def test_checkin_before_habit_start_date_is_rejected(
    client,
    auth_headers,
):
    habit = create_habit(client, auth_headers)

    yesterday = date.today() - timedelta(days=1)

    response = client.post(
        f"/habits/{habit['id']}/check-ins",
        headers=auth_headers,
        json={
            "log_date": yesterday.isoformat(),
            "completed": True,
        },
    )

    assert response.status_code == 400


def test_checkin_for_nonexistent_habit(client, auth_headers):
    response = client.post(
        "/habits/9999/check-ins",
        headers=auth_headers,
        json={
            "log_date": date.today().isoformat(),
            "completed": True,
        },
    )

    assert response.status_code == 404


def test_user_cannot_checkin_another_users_habit(
    client,
    auth_headers,
    second_user_headers,
):
    habit_response = client.post(
        "/habits",
        headers=auth_headers,
        json={"name": "Reading"},
    )

    habit_id = habit_response.json()["id"]

    response = client.post(
        f"/habits/{habit_id}/check-ins",
        headers=second_user_headers,
        json={
            "log_date": date.today().isoformat(),
            "completed": True,
        },
    )

    assert response.status_code == 404


def test_checkin_requires_authentication(client):
    response = client.post(
        "/habits/1/check-ins",
        json={
            "log_date": date.today().isoformat(),
            "completed": True,
        },
    )

    assert response.status_code == 401
