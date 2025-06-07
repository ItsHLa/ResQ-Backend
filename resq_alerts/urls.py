from django.urls import path
from . import views

urlpatterns = [
    path("emergency/types/", views.EmergencyTypes.as_view()),
    path("assist/", views.AssistView.as_view()),
]


