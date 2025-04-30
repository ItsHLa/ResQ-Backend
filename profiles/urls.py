from django.urls import path
from . import views

urlpatterns = [
    path("", views.ProfileDetailsView.as_view(), name="profile"),
    path("delete/", views.ProfileDetailsView.as_view(), name="delete_profile"),
    path("update/photo/", views.ProfilePhotoView.as_view(), name="update_photo"),
    path("update/user/info/", views.UserInfoView.as_view(), name="update_user_info"),
    path("update/personal/info/", views.ProfileDetailsView.as_view(), name="update_personal_info"),
]


