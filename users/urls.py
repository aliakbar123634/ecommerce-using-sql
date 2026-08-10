from django.urls import path

from .views import (
    UserListCreateView,
    UserDetailView,
)


urlpatterns = [

    # GET all users
    # POST new user
    path(
        "",
        UserListCreateView.as_view(),
        name="user-list-create"
    ),

    # GET single user
    # PUT
    # PATCH
    # DELETE
    path(
        "<int:user_id>/",
        UserDetailView.as_view(),
        name="user-detail"
    ),
]