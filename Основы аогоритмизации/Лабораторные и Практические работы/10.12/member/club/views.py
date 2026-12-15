from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from .models import Enrollment


def login_view(request):
    if request.user.is_authenticated:
        return redirect('profile')
    form = AuthenticationForm(request, data=request.POST if request.method == 'POST' else None)
    form.fields['username'].label = 'Логин'
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('profile')
    return render(request, 'login.html', {'form': form})


def register_view(request):
    form = UserCreationForm(request.POST if request.method == 'POST' else None)
    form.fields['username'].label = 'Логин'
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('login')
    return render(request, 'signup.html', {'form': form})


@login_required
def profile_view(request):
    records = Enrollment.objects.filter(user=request.user).select_related('event').order_by('event__date')
    return render(request, 'profile.html', {'records': records})


@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')
