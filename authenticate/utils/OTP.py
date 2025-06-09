from django.conf import settings
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver
import random
from django.db import models

from utils.encryption_helper import EncryptorHelper

# from utils.sending_email_service import OTPService

User = settings.AUTH_USER_MODEL

class OTPManager(models.Manager):
    
    
    def verify_otp (self, email, purpose, code):
        otp = OTP.objects.filter(email=email,purpose =purpose).order_by("-created").first()
        if otp.is_expired():
            otp.delete()
            return False, {'error' : "Your OTP is expired"}
        if not otp.is_correct(code):
            return False, {'error' : "Your OTP is incorrect"}
        otp.delete()
        # OTP.objects.filter(email=email,purpose =purpose).delete()
        return True, {"msg" : "success"}
    
       

class OTP(models.Model):
    email = models.EmailField()
    code = models.CharField(max_length=6 , default=random.randint(100000, 999999))
    created = models.DateTimeField(auto_now_add=True)
    expiry = models.DateTimeField(null=True)
    purpose = models.CharField(max_length=6, null=True )
    
    def is_expired(self):
        return timezone.now() > self.expiry
    
    def is_correct(self , code):
        return code == self.code
    
    objects = OTPManager()
    

