from django.urls import path

from .api_views import MyGivenReviewsAPIView, ReviewCreateAPIView, UserReviewListAPIView

app_name = "review_rating_api"

urlpatterns = [
    path("reviews/given/", MyGivenReviewsAPIView.as_view(), name="given-reviews"),
    path(
        "profiles/<str:username>/reviews/",
        UserReviewListAPIView.as_view(),
        name="user-review-list",
    ),
    path(
        "transactions/<uuid:transaction_id>/reviews/",
        ReviewCreateAPIView.as_view(),
        name="review-create",
    ),
]
