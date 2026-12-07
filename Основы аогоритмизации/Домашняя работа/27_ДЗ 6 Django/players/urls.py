from django.urls import path
from django.views.generic import RedirectView
from .views import club_view, login_view, logout_view

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="club", permanent=False)),
    path("login/", login_view, name="login"),
    path("club/", club_view, name="club"),
    path("logout/", logout_view, name="logout"),
]
