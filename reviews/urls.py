from django.urls import path

from .views import (
    ReviewListCreateView,
    ReviewDetailView,
)


urlpatterns = [

    # GET all reviews
    # POST new review
    path(
        "reviews/",
        ReviewListCreateView.as_view(),
        name="review-list-create"
    ),

    # GET single review
    # PUT review
    # DELETE review
    path(
        "reviews/<int:review_id>/",
        ReviewDetailView.as_view(),
        name="review-detail"
    ),
]