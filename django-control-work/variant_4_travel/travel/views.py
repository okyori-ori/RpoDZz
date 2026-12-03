from django.shortcuts import render
from .models import Tour


def tours(request):
    items = Tour.objects.all()
    return render(request, 'tours.html', {'tours': items})


def contacts(request):
    return render(request, 'contacts.html')
