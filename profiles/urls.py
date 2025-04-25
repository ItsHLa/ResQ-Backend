from django.urls import path
from . import views

urlpatterns = [
    path("", views.ProfileDetailsView.as_view(), name="profile"),
    path("update/personal/info/", views.ProfileDetailsView.as_view(), name="update_personal_info"),
    path("delete/", views.ProfileDetailsView.as_view(), name="delete_profile"),
]


