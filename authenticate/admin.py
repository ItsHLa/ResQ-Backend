from django.contrib import admin

from authenticate.models import User
# from authenticate.utils.OTP import OTP
from authenticate.utils.password_history import PasswordHistory
from authenticate.utils.auth_audit import AuthAuditing

# from profiles.models import Profile
from .models import  User

admin.site.register(PasswordHistory)
admin.site.register(AuthAuditing)
# admin.site.register(OTP)
admin.site.register(User)
