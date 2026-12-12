import os
import httpx


API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://localhost:5005",
)


def api_request(
    method,
    endpoint,
    user_id=None,
    params=None,
    json=None,
    files=None,
):
    headers = {}

    if user_id:
        headers["X-User-Id"] = user_id

    with httpx.Client(
        base_url=API_BASE_URL,
        timeout=30.0,
    ) as client:
        response = client.request(
            method=method,
            url=endpoint,
            headers=headers,
            params=params,
            json=json,
            files=files,
        )

        response.raise_for_status()

        if response.status_code == 204:
            return None

        return response.json()

def create_user(data):
    return api_request(
        "POST",
        "/users",
        json=data,
    )
    
def create_session(user_id):
    return api_request(
        "POST",
        "/sessions",
        json={"id": user_id},
    )

def get_user_profile(user_id):
    return api_request(
        "GET",
        "/users/me",
        user_id=user_id,
    )

def get_profile_picture_url(profile_picture):
    if not profile_picture:
        return None

    return (
        f"{API_BASE_URL.rstrip('/')}/media/"
        f"{profile_picture.lstrip('/')}"
    )

def update_user_profile(user_id, data):
    return api_request(
        "PATCH",
        f"/user/{user_id}",
        user_id=user_id,
        json=data,
    )
    
def upload_profile_picture(user_id, uploaded_file):
    return api_request(
        "POST",
        "/users/me/profile-picture",
        user_id=user_id,
        files={
            "file": (
                uploaded_file.name,
                uploaded_file,
                uploaded_file.content_type,
            )
        },
    )
    

    
def list_tasks(user_id, skip=0, limit=100):
    return api_request(
        "GET",
        "/tasks",
        user_id=user_id,
        params={"skip": skip, "limit": limit},
    )


def create_task(user_id, data):
    return api_request(
        "POST",
        "/tasks",
        user_id=user_id,
        json=data,
    )


def get_task(user_id, task_id):
    return api_request(
        "GET",
        f"/tasks/{task_id}",
        user_id=user_id,
    )


def update_task(user_id, task_id, data):
    return api_request(
        "PUT",
        f"/tasks/{task_id}",
        user_id=user_id,
        json=data,
    )


def delete_task(user_id, task_id):
    return api_request(
        "DELETE",
        f"/tasks/{task_id}",
        user_id=user_id,
    )