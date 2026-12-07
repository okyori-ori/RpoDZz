from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST


def login_view(request):
    form = AuthenticationForm(request, data=request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("club")
    return render(request, "players/login.html", {"form":form})


@login_required(login_url="/login/")
def club_view(request):
    return render(request, "players/club.html")


@require_POST
def logout_view(request):
    logout(request)
    return redirect("login")
