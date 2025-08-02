from django.urls import path
from . import views

urlpatterns = [
    path("emergency/types/", views.EmergencyTypes.as_view()),
    path("assist/", views.AlertDetailsView.as_view()),
    path("get/info/", views.AlertDetailsView.as_view()),
    path("location/track/", views.LocationTrackingView.as_view()),
]


