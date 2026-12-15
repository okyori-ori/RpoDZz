from django.urls import path
from . import views

urlpatterns = [path('', views.movie_list, name='movie_list')]
for kind in views.FORMS:
    urlpatterns.append(path(f'{kind}/add/', views.add, {'kind': kind}, name='add_' + kind))
