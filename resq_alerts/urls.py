from django.urls import path
from . import views

urlpatterns = [
    path("emergency/types/", views.EmergencyTypes.as_view()),
    path("assist/", views.AlertDetailsView.as_view()),
    path("users/reports/", views.UserReportsView.as_view()),
    path("report/delete/", views.UserReportsView.as_view()),
    path("users/damaged/get/", views.DamagedUsersView.as_view()),
    path("users/damaged/mark/", views.DamagedUsersView.as_view()),
    path("location/track/", views.LocationTrackingView.as_view()),
]


