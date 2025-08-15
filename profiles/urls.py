from django.urls import path
from .views import *

urlpatterns = [
    path("",  profile_views.ProfileDetailsView.as_view(), name="profile"),
    path("delete/", profile_views.ProfileDetailsView.as_view(), name="delete"),
    path("deactivate/", user_account_views.DeactivateAccountView.as_view(), name="deactivate"),
    path("update/photo/", profile_views.ProfilePhotoView.as_view(), name="update_photo"),
    path("delete/photo/", profile_views.ProfilePhotoView.as_view(), name="update_photo"),
    path("get/photos/", profile_views.ProfilePhotoView.as_view(), name="get_photo"),
    path("team/skills/post/", team_skill_view.TeamSkillsView.as_view(), name="post_emergency_info"),
    path("team/skills/get/", team_skill_view.TeamSkillsView.as_view(), name="get_emergency_info"),
    path("update/user/info/", user_account_views.UserInfoView.as_view(), name="update_user_info"),
    path("search/", user_account_views.UserInfoView.as_view(), name="search_user"),
    path("safty/add/", safty_views.MySafetyView.as_view(), name="set_close_user"),
    path("safty/remove/", safty_views.MySafetyView.as_view(), name="remove_close_user"),
    path("safty/", safty_views.MySafetyView.as_view(), name="mark_safe_to_close_users"),
    path("user/status/", safty_views.MarkSafeView.as_view(), name="mark_safe_to_close_users"),
    path("mark/status/", safty_views.MarkSafeView.as_view(), name="mark_safe"),
    path("update/personal/info/", profile_views.ProfileDetailsView.as_view(), name="update_personal_info"),
]


