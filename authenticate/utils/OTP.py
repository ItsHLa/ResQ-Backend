from django.conf import settings
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver
import random
from django.db import models

# from utils.sending_email_service import OTPService

User = settings.AUTH_USER_MODEL

class OTP(models.Model):
    email = models.EmailField()
    user = models.ForeignKey(User, related_name='otp', on_delete=models.CASCADE , null=True)
    code = models.CharField(max_length=6 , default=random.randint(100000, 999999))
    created = models.DateTimeField(auto_now_add=True)
    expiry = models.DateTimeField(null=True)
    
    def is_expired(self):
        return timezone.now() > self.expiry
    
    def is_correct(self , code):
        return code == self.code
 