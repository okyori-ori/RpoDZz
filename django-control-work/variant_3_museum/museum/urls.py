from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('exhibits/', views.exhibits, name='exhibits'),
    path('exhibits/<int:pk>/', views.exhibit_detail, name='exhibit_detail'),
]
