from django.urls import path
from . import views

urlpatterns = [
    path("emergency/types/", views.EmergencyTypes.as_view()),
    path("update/<str:alert>/status/", views.TeamStatusView.as_view()),
]


