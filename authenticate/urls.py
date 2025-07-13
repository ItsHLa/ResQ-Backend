from django.urls import path
from .views import *

urlpatterns = [
    path("otp/generate/<str:purpose>/", generate_otp.GenerateOTPView.as_view(), name="generate_otp"),
    path("signup/<str:role>/", sign_up.SignUpView.as_view(), name="signup"),
    path("login/", login.LoginView.as_view(), name="login"),
    path("logout/", log_out.LogOutView.as_view(), name="logout"),
    path("password/change/", change_password.ChangePasswordView.as_view(), name="change_password"),
    path('password/reset/', reset_password.PasswordResetConfirmView.as_view(), name='rest_password'),
    path("audit/", auth_audit.AuditAuthView.as_view(), name="generate_otp"),
]


