from datetime import date, timedelta
from app.models import Habit
from tests.conftest import auth_headers

def create_habit(client, headers, name="Reading"):
    response = client.post(
        "/habits",
        headers=headers,
        json={
            "name": name,
            "description": "Read for 30 minutes daily",
        },
    )
    assert response.status_code == 201
    return response.json()


def move_habit_start_date(db, habit_id, start_date):
    habit = db.get(Habit, habit_id)
    habit.start_date = start_date
    db.commit()


def test_create_habit(client, auth_headers):
    response = client.post(
        "/habits",
        headers=auth_headers,
        json={
            "name": "Exercise",
            "description": "Daily workout",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Exercise"
    assert data["description"] == "Daily workout"
    assert data["is_active"] is True
    assert "id" in data


def test_create_habit_without_description(client, auth_headers):
    response = client.post(
        "/habits",
        headers=auth_headers,
        json={"name": "Meditation"},
    )

    assert response.status_code == 201
    assert response.json()["description"] is None


def test_create_habit_with_invalid_data(client, auth_headers):
    response = client.post(
        "/habits",
        headers=auth_headers,
        json={"name": ""},
    )
    assert response.status_code == 422


def test_get_all_habits(client, auth_headers):
    create_habit(client, auth_headers, "Reading")
    create_habit(client, auth_headers, "Exercise")
    response = client.get(
        "/habits",
        headers=auth_headers,
    )
    assert response.status_code == 200
    habits = response.json()
    assert len(habits) == 2
    assert {habit["name"] for habit in habits} == {
        "Reading",
        "Exercise",
    }


def test_get_empty_habit_list(client, auth_headers):
    response = client.get(
        "/habits",
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json() == []


def test_get_single_habit(client, auth_headers):
    habit = create_habit(client, auth_headers)
    response = client.get(
        f"/habits/{habit['id']}",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == habit["id"]
    assert data["name"] == "Reading"
    assert data["check_ins"] == []


def test_get_nonexistent_habit(client, auth_headers):
    response = client.get(
        "/habits/9999",
        headers=auth_headers,
    )
    assert response.status_code == 404


def test_update_habit(client, auth_headers):
    habit = create_habit(client, auth_headers)
    response = client.patch(
        f"/habits/{habit['id']}",
        headers=auth_headers,
        json={
            "name": "Reading Books",
            "description": "Read for one hour",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Reading Books"
    assert data["description"] == "Read for one hour"


def test_pause_habit(client, auth_headers):
    habit = create_habit(client, auth_headers)
    response = client.patch(
        f"/habits/{habit['id']}",
        headers=auth_headers,
        json={"is_active": False},
    )
    assert response.status_code == 200
    assert response.json()["is_active"] is False


def test_resume_habit(client, auth_headers):
    habit = create_habit(client, auth_headers)
    client.patch(
        f"/habits/{habit['id']}",
        headers=auth_headers,
        json={"is_active": False},
    )
    response = client.patch(
        f"/habits/{habit['id']}",
        headers=auth_headers,
        json={"is_active": True},
    )
    assert response.status_code == 200
    assert response.json()["is_active"] is True


def test_update_nonexistent_habit(client, auth_headers):
    response = client.patch(
        "/habits/9999",
        headers=auth_headers,
        json={"name": "Updated"},
    )
    assert response.status_code == 404


def test_delete_habit(client, auth_headers):
    habit = create_habit(client, auth_headers)
    response = client.delete(
        f"/habits/{habit['id']}",
        headers=auth_headers,
    )
    assert response.status_code == 204

    get_response = client.get(
        f"/habits/{habit['id']}",
        headers=auth_headers,
    )
    assert get_response.status_code == 404


def test_user_cannot_access_another_users_habit(client, auth_headers, second_user_headers):
    habit = create_habit(client, auth_headers)
    response = client.get(
        f"/habits/{habit['id']}",
        headers=second_user_headers,
    )
    assert response.status_code == 404


def test_user_cannot_update_another_users_habit(client, auth_headers, second_user_headers):
    habit = create_habit(client, auth_headers)
    response = client.patch(
        f"/habits/{habit['id']}",
        headers=second_user_headers,
        json={"name": "Stolen Habit"},
    )

    assert response.status_code == 404


def test_user_cannot_delete_another_users_habit(client, auth_headers, second_user_headers):
    habit = create_habit(client, auth_headers)
    response = client.delete(
        f"/habits/{habit['id']}",
        headers=second_user_headers,
    )
    assert response.status_code == 404


def test_history_date_filter_and_pagination(client, auth_headers, db):
    habit = create_habit(client, auth_headers)

    today = date.today()

    move_habit_start_date(
        db,
        habit["id"],
        today - timedelta(days=4),
    )

    for days_ago in [2, 1, 0]:
        response = client.post(
            f"/habits/{habit['id']}/check-ins",
            headers=auth_headers,
            json={
                "log_date": (today - timedelta(days=days_ago)).isoformat(),
                "completed": True,
            },
        )

        assert response.status_code == 201

    response = client.get(
        f"/habits/{habit['id']}",
        headers=auth_headers,
        params={
            "start_date": (today - timedelta(days=1)).isoformat(),
            "end_date": today.isoformat(),
            "skip": 0,
            "limit": 1,
        },
    )

    assert response.status_code == 200
    check_ins = response.json()["check_ins"]
    assert len(check_ins) == 1
    assert check_ins[0]["log_date"] == today.isoformat()

    response = client.get(
        f"/habits/{habit['id']}",
        headers=auth_headers,
        params={
            "skip": 1,
            "limit": 2,
        },
    )

    assert response.status_code == 200
    check_ins = response.json()["check_ins"]
    assert len(check_ins) == 2
    assert check_ins[0]["log_date"] == (
        today - timedelta(days=1)
    ).isoformat()

    assert check_ins[1]["log_date"] == (
        today - timedelta(days=2)
    ).isoformat()


def test_history_rejects_invalid_date_range(client, auth_headers):
    habit = create_habit(client, auth_headers)
    today = date.today()
    response = client.get(
        f"/habits/{habit['id']}",
        headers=auth_headers,
        params={
            "start_date": (today + timedelta(days=1)).isoformat(),
            "end_date": today.isoformat(),
        },
    )
    assert response.status_code == 400
