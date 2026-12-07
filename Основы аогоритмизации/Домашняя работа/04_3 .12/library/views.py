from django.shortcuts import redirect, render
from .forms import BookForm
from .models import Book


def book_list(request):
    books = Book.objects.select_related("author").order_by("title", "id")
    return render(request, "library/list.html", {"books":books})


def book_create(request):
    form = BookForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("book_list")
    return render(request, "library/create.html", {"form":form})

from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.views.decorators.http import require_POST


def login_view(request):
    form = AuthenticationForm(request, data=request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("profile")
    return render(request, "library/login.html", {"form": form})


@login_required(login_url="/login/")
def profile(request):
    return render(request, "library/profile.html")


@require_POST
def logout_view(request):
    logout(request)
    return redirect("login")
