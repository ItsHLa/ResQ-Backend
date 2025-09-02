from abc import ABC
from datetime import timezone

import logging
logging.basicConfig(level=logging.DEBUG)

from django.core.mail import send_mail
from django.conf import settings

from authenticate.models import User
from authenticate.utils.OTP import OTP


class OTPService(ABC):
    
    @classmethod
    def sendOTPByEmail(cls, purpose, email, code):
        match = {
            "signup" : "Email Verification",
            "reset" : "Reset Password"
        }
        try:
            send_mail(
            subject= match[purpose] ,
            message= f"Welcome, your verification code is {code}. It expires in 7 minutes.",
            from_email='resqteambackup@gmail.com',
            recipient_list=[email],
            fail_silently = False
            )
        except Exception as e:
                print(f"Error: {e}")
            
        
        
    
    @classmethod
    def verifyOTP(cls, data):
        
        user = User.objects.get(email = data['email'])
        otp = OTP.objects.filter(user=user).order_by("-expiry").first()
        
        if(otp.expiry > timezone.now()):
            if(otp.otp_code == data['otp']):
                user.is_active = True
                user.save()
                return True
        return False
    
