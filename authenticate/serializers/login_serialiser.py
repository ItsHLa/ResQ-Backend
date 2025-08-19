from rest_framework import serializers

from authenticate.models import User

from authenticate.utils.auth_audit import AuthAuditing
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
    
    
    def password_isvalid(self, user : User, password):
        if not PasswordManager.validate_new_password(password):
            raise serializers.ValidationError({'error': "Your password must include: at least 8 characters with a mix of uppercase and lowercase letters, numbers, and special symbols"})
        if not user.check_password(password):
            raise serializers.ValidationError({'error' : 'password dose not match.'})
        return True
    
    def email_exists(self, email):
        """Check if the email is already registered."""
        user = User.objects.filter(email=email).first()
        if not user:
            raise serializers.ValidationError({'error' : 'User With This Email dosent Exists.'})
        return user
         