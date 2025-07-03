from django.urls import path
from . import views

urlpatterns = [
    path("", views.ProfileDetailsView.as_view(), name="profile"),
    path("delete/", views.ProfileDetailsView.as_view(), name="delete"),
    path("deactivate/", views.DeactivateAccountView.as_view(), name="deactivate"),
    path("update/photo/", views.ProfilePhotoView.as_view(), name="update_photo"),
    path("get/photos/", views.ProfilePhotoView.as_view(), name="get_photo"),
    path("team/skills/post/", views.TeamSkillsView.as_view(), name="post_emergency_info"),
    path("team/skills/get/", views.TeamSkillsView.as_view(), name="get_emergency_info"),
    path("update/user/info/", views.UserInfoView.as_view(), name="update_user_info"),
    path("search/", views.UserInfoView.as_view(), name="search_user"),
    path("close/", views.CloseCircule.as_view(), name="set_close_user"),
    path("mark/safe/close/", views.CloseCircule.as_view(), name="mark_safe_to_close_users"),
    path("mark/safe/", views.MarkSafeView.as_view(), name="mark_safe"),
    path("update/personal/info/", views.ProfileDetailsView.as_view(), name="update_personal_info"),
]


