from django.urls import path
from . import views

urlpatterns = [
    path('', views.tours, name='home'),
    path('tours/', views.tours, name='tours'),
    path('contacts/', views.contacts, name='contacts'),
]
