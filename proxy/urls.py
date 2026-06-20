from django.urls import path
from .views import GitHubUserView

urlpatterns = [
    # <str:username> is a placeholder that captures whatever's in that slot
    # and passes it to the view as `username`. Like Flask's <username>.
    path("github/<str:username>/", GitHubUserView.as_view()),
]