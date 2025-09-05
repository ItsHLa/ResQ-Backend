from rest_framework import serializers

from authenticate.models import User

from authenticate.utils.auth_audit import AuthAuditing
from authenticate.utils.failed_login_attempts import FailedLoginAttempts
from authenticate.utils.ip_address import IPAddress
from authenticate.utils.password_history import PasswordManager
from utils.encryption_serializer import SerializerBaseEncryptedSerializer


class LoginSerializer(SerializerBaseEncryptedSerializer):
    ENCRYPTED_FIELDS = ["email"]
    email = serializers.EmailField()
    password = serializers.CharField()
    

    
    def audit_login(self, user, request):
        return AuthAuditing.objects.audit(
            request=request,
            user = user,
            action = "Logged in"
        )
        
    def check_login_attempts(self, id):
        if FailedLoginAttempts.is_too_many_attempts_cache(id):
            raise serializers.ValidationError({
                'error': 'Too many failed attempts. Wait 15 minutes.'
            })
    
    def password_isvalid(self, user : User, password):
        if not PasswordManager.validate_new_password(password):
            raise serializers.ValidationError({'error': "Your password must include: at least 8 characters with a mix of uppercase and lowercase letters, numbers, and special symbols"})
        if not user.check_password(password):
            
            self.check_login_attempts(user.id)
           
            FailedLoginAttempts.record_failed_login_cache(user.id)
            raise serializers.ValidationError({'error' : 'Password dose not match.'})
        self.check_login_attempts(user.id)
        FailedLoginAttempts.delete(user.id)
        return True
    
    def email_exists(self, email):
        """Check if the email is already registered."""
        user = User.objects.filter(email=email).first()
        if not user:
            raise serializers.ValidationError({'error' : 'User With This Email dosent Exists.'})
        return user
         