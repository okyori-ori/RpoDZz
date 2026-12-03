from django.shortcuts import render, get_object_or_404
from .models import Exhibit


def home(request):
    return render(request, 'home.html')


def exhibits(request):
    items = Exhibit.objects.all()
    return render(request, 'exhibits.html', {'exhibits': items})


def exhibit_detail(request, pk):
    exhibit = get_object_or_404(Exhibit, pk=pk)
    return render(request, 'exhibit_detail.html', {'exhibit': exhibit})
