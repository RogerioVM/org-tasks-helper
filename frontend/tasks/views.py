import httpx
from django.contrib import messages
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST

from .forms import SessionForm, TaskForm, UserCreateForm
from .services import api


def register(request):
    if request.method == "POST":
        form = UserCreateForm(request.POST)

        if form.is_valid():
            try:
                result = api.create_user(form.cleaned_data)
                request.session["user_id"] = result["id"]

                user = api.create_session(result["id"])
                request.session["user_name"] = user["name"]

                return redirect("index")

            except httpx.HTTPError:
                messages.error(request, "Could not create account.")

    else:
        form = UserCreateForm()

    return render(request, "tasks/register.html", {"form": form})

def login(request):
    if request.method == "POST":
        form = SessionForm(request.POST)

        if form.is_valid():
            user_id = form.cleaned_data["user_id"]

            try:
                user = api.create_session(user_id)

                request.session["user_id"] = user_id
                request.session["user_name"] = user["name"]

                return redirect("index")

            except httpx.HTTPStatusError as exc:
                if exc.response.status_code == 401:
                    form.add_error(
                        "user_id",
                        "Invalid user ID.",
                    )
                else:
                    messages.error(request, "API error.")

            except httpx.RequestError:
                messages.error(request, "Could not connect to API.")

    else:
        form = SessionForm()

    return render(request, "tasks/login.html", {"form": form})


def logout(request):
    request.session.flush()
    return redirect("login")


def index(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login")

    try:
        tasks = api.list_tasks(user_id)
    except httpx.HTTPError:
        messages.error(request, "Could not load tasks.")
        tasks = []

    return render(request, "tasks/index.html", {"tasks": tasks})


def create_task(request):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login")

    if request.method == "POST":
        form = TaskForm(request.POST)

        if form.is_valid():
            data = form.cleaned_data.copy()

            data["first_date"] = data["first_date"].isoformat()
            data["date"] = data["date"].isoformat()

            try:
                api.create_task(user_id, data)
                return redirect("index")

            except httpx.HTTPError:
                messages.error(request, "Could not create task.")

    else:
        form = TaskForm()

    return render(request, "tasks/create.html", {"form": form})


def edit_task(request, task_id):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login")

    try:
        task = api.get_task(user_id, task_id)
    except httpx.HTTPError:
        messages.error(request, "Could not load task.")
        return redirect("index")

    if request.method == "POST":
        form = TaskForm(request.POST)

        if form.is_valid():
            data = form.cleaned_data.copy()

            data["first_date"] = data["first_date"].isoformat()
            data["date"] = data["date"].isoformat()

            try:
                api.update_task(user_id, task_id, data)
                return redirect("index")

            except httpx.HTTPError:
                messages.error(request, "Could not update task.")

    else:
        form = TaskForm(initial=task)

    return render(
        request,
        "tasks/edit.html",
        {"form": form, "task": task},
    )


@require_POST
def delete_task(request, task_id):
    user_id = request.session.get("user_id")

    if not user_id:
        return redirect("login")

    try:
        api.delete_task(user_id, task_id)
    except httpx.HTTPError:
        messages.error(request, "Could not delete task.")

    return redirect("index")