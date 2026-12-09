from django.urls import include, path

urlpatterns = [
    path("", include("apps.clothing_catalog.api_urls")),
    path("", include("apps.user_profile.api_urls")),
    path("", include("apps.review_rating.api_urls")),
    path("chat/", include("apps.chat.api_urls")),
    path("", include("apps.swap_request.api_urls")),
    path("", include("apps.transaction.api_urls")),
]
