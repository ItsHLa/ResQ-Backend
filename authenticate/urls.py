from django.urls import path
from . import views

urlpatterns = [
    path("otp/generate/<str:purpose>/", views.GenerateOTPView.as_view(), name="generate_otp"),
    path("signup/<str:role>/", views.SignUpView.as_view(), name="signup"),
    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", views.LogOutView.as_view(), name="logout"),
    path("password/change/", views.ChangePasswordView.as_view(), name="change_password"),
    
    
    path('password/reset/<str:uid>/', views.PasswordResetConfirmView.as_view(), name='rest_password')
]


