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


def set_start_date(db, habit_id, start_date):
    habit = db.get(Habit, habit_id)
    habit.start_date = start_date
    db.commit()


def create_checkin(client, headers, habit_id, log_date, completed=True):
    response = client.post(
        f"/habits/{habit_id}/check-ins",
        headers=headers,
        json={
            "log_date": log_date.isoformat(),
            "completed": completed,
        },
    )

    assert response.status_code == 201
    return response.json()


def test_empty_dashboard(client, auth_headers):
    response = client.get(
        "/dashboard/progress",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_habits"] == 0
    assert data["active_habits"] == 0
    assert data["total_completed_checkins"] == 0
    assert data["habits"] == []


def test_dashboard_habit_counts(client, auth_headers):
    first_habit = create_habit(client, auth_headers, "Reading")
    second_habit = create_habit(client, auth_headers, "Exercise")
    #pause the 2nd habit
    client.patch(
        f"/habits/{second_habit['id']}",
        headers=auth_headers,
        json={"is_active": False},
    )

    response = client.get(
        "/dashboard/progress",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()

    assert data["total_habits"] == 2
    assert data["active_habits"] == 1


def test_dashboard_completed_checkin_count(client, auth_headers,db):
    habit = create_habit(client, auth_headers)
    today = date.today()
    set_start_date(
        db,
        habit["id"],
        today - timedelta(days=2),
    )

    create_checkin(
        client,
        auth_headers,
        habit["id"],
        today,
        True,
    )

    create_checkin(
        client,
        auth_headers,
        habit["id"],
        today - timedelta(days=1),
        True,
    )

    create_checkin(
        client,
        auth_headers,
        habit["id"],
        today - timedelta(days=2),
        False,
    )

    response = client.get(
        "/dashboard/progress",
        headers=auth_headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_completed_checkins"] == 2


def test_dashboard_streak_and_completion_rate(
    client,
    auth_headers,
    db,
):
    habit = create_habit(client, auth_headers)
    today = date.today()
    set_start_date(
        db,
        habit["id"],
        today - timedelta(days=3),
    )

    create_checkin(
        client,
        auth_headers,
        habit["id"],
        today,
    )

    create_checkin(
        client,
        auth_headers,
        habit["id"],
        today - timedelta(days=1),
    )

    response = client.get(
        "/dashboard/progress",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    progress = next(
        item
        for item in data["habits"]
        if item["habit_id"] == habit["id"]
    )
    assert progress["completed_days"] == 2
    assert progress["elapsed_days"] == 4

    assert progress["completion_rate"] == 50.0

    assert progress["current_streak"] == 2
    assert progress["best_streak"] == 2


def test_current_streak_allows_missing_today_checkin(client, auth_headers, db):
    habit = create_habit(client, auth_headers)
    today = date.today()
    set_start_date(
        db,
        habit["id"],
        today - timedelta(days=3),
    )

    create_checkin(
        client,
        auth_headers,
        habit["id"],
        today - timedelta(days=1),
    )

    create_checkin(
        client,
        auth_headers,
        habit["id"],
        today - timedelta(days=2),
    )

    response = client.get(
        "/dashboard/progress",
        headers=auth_headers,
    )

    assert response.status_code == 200
    progress = response.json()["habits"][0]
    assert progress["current_streak"] == 2


def test_best_streak_is_longest_consecutive_sequence(client, auth_headers, db):
    habit = create_habit(client, auth_headers)
    today = date.today()
    set_start_date(
        db,
        habit["id"],
        today - timedelta(days=6),
    )

    for days_ago in [4, 3, 2]:
        create_checkin(
            client,
            auth_headers,
            habit["id"],
            today - timedelta(days=days_ago),
        )


    create_checkin(
        client,
        auth_headers,
        habit["id"],
        today,
    )

    response = client.get(
        "/dashboard/progress",
        headers=auth_headers,
    )

    assert response.status_code == 200
    progress = response.json()["habits"][0]
    assert progress["best_streak"] == 3
    assert progress["current_streak"] == 1


def test_dashboard_does_not_include_other_users_habits(client, auth_headers, second_user_headers):
    create_habit(client, auth_headers, "User One Habit")
    create_habit(client, second_user_headers, "User Two Habit")

    response = client.get(
        "/dashboard/progress",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json() 
    assert data["total_habits"] == 1
    assert data["habits"][0]["name"] == "User One Habit"
