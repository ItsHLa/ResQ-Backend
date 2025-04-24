from django.urls import path
from . import views

urlpatterns = [
    path("update/<str:alert>/teamstatus/", views.TeamStatusView.as_view()),
]


