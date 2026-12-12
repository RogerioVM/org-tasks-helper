from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("register/", views.register, name="register"),
    path("login/", views.login, name="login"),
    path("logout/", views.logout, name="logout"),
    path("create/", views.create_task, name="create_task"),
    path(
        "edit/<int:task_id>/",
        views.edit_task,
        name="edit_task",
    ),
    path(
    "profile/",
    views.profile,
    name="profile",
    ),
    path(
    "profile/upload/",
    views.upload_profile_picture,
    name="upload_profile_picture",
    ),
    path(
        "delete/<int:task_id>/",
        views.delete_task,
        name="delete_task",
    ),
]