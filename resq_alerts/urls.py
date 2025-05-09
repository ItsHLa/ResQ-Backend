from django.urls import path
from . import views

urlpatterns = [
    path("update/<str:alert>/status/", views.TeamStatusView.as_view()),
]


