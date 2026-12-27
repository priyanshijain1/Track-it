import os
import token
import requests

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

class APIError(Exception):
    """Raised when the FastAPI backend returns an error."""

    def __init__(self, message, status_code=None):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def api_request(
    method,
    path,
    token=None,
    params=None,
    json=None,
    data=None,
):
    """
    Send an HTTP request to the FastAPI backend.
    token: JWT access token, if authentication is required.
    params: URL query parameters.
    json: JSON request body.
    data: Form data, used by OAuth2 login.
    """

    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    url = f"{API_BASE_URL}{path}"
    try:
        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            params=params,
            json=json,
            data=data,
            timeout=15,
        )

    except requests.exceptions.ConnectionError:
        raise APIError("Cannot connect to FastAPI. Is the backend running?")

    except requests.exceptions.Timeout:
        raise APIError("The server took too long to respond.")

    except requests.exceptions.RequestException as exc:
        raise APIError(f"Request failed: {exc}")

    if not response.ok:
        try:
            error_data = response.json()
            detail = error_data.get("detail", error_data)
        except ValueError:
            detail = response.text or "Unknown server error"

        raise APIError(
            str(detail),
            response.status_code
        )

    if response.status_code == 204:
        return None

    if not response.content:
        return None

    return response.json()




def register_user(name, email, password):
    return api_request(
        "POST",
        "/auth/register",
        json={
            "name": name,
            "email": email,
            "password": password,
        },
    )


def login_user(email, password):
    return api_request(
        "POST",
        "/auth/token",
        data={
            "username": email,
            "password": password,
        },
    )


def get_current_user(token):
    return api_request(
        "GET",
        "/auth/me",
        token=token,
    )




def get_habits(token):
    return api_request(
        "GET",
        "/habits",
        token=token,
    )


def create_habit(token, name, description=None):
    return api_request(
        "POST",
        "/habits",
        token=token,
        json={
            "name": name,
            "description": description or None,
        },
    )


def update_habit(token, habit_id, updates):
    return api_request(
        "PATCH",
        f"/habits/{habit_id}",
        token=token,
        json=updates,
    )


def delete_habit(token, habit_id):
    return api_request(
        "DELETE",
        f"/habits/{habit_id}",
        token=token,
    )




def create_checkin(token, habit_id, log_date, completed=True):
    return api_request(
        "POST",
        f"/habits/{habit_id}/check-ins",
        token=token,
        json={
            "log_date": log_date.isoformat(),
            "completed": completed,
        },
    )




def get_habit_details(
    token,
    habit_id,
    start_date=None,
    end_date=None,
    skip=0,
    limit=10,
):
    params = {
        "skip": skip,
        "limit": limit,
    }

    if start_date:
        params["start_date"] = start_date.isoformat()

    if end_date:
        params["end_date"] = end_date.isoformat()

    return api_request(
        "GET",
        f"/habits/{habit_id}",
        token=token,
        params=params,
    )



def get_dashboard_progress(token):
    return api_request(
        "GET",
        "/dashboard/progress",
        token=token,
    )
