from venv import logger
from authenticate.models import User
from authenticate.utils.OTP import OTP
from authenticate.utils.password_history import PasswordManager
from utils.encryption_serializer import SerializerBaseEncryptedSerializer
from utils.status import Status
from rest_framework import serializers

class PasswordResetConfirmSerializer(SerializerBaseEncryptedSerializer):
    ENCRYPTED_FIELDS = ["email"]
    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6)
    confirm_password = serializers.CharField(write_only=True,required=True)
    new_password = serializers.CharField(write_only=True,required=True)
    
    def validate_password(self, new_password, confirm_password):
        
        if new_password != confirm_password:
            raise serializers.ValidationError({
                'error': 'Password do not match'},code=Status.BAD_REQUEST)
        
        if not PasswordManager.validate_new_password(new_password):
            raise serializers.ValidationError({
                'new_password': "Your password must include: at least 8 characters with a mix of uppercase and lowercase letters, numbers, and special symbols"},code=Status.BAD_REQUEST)
            
        return True
    
    
    
    def reset_password(self,  validated_data):
        email = validated_data["email"]
        verify,msg = OTP.check_OTP(email=email, purpose="reset", code=validated_data["otp"])
        
        
        if not verify:
            raise  serializers.ValidationError(msg, code=Status.BAD_REQUEST)
        
        user = User.objects.get(email = email)
        
        try:
            value = User.objects.change_password(user, validated_data["new_password"])
            return value 
        except Exception as e:
            raise  serializers.ValidationError({"error" : "User with this email dose not exists"}, code=Status.BAD_REQUEST)
            # logger.error(f"Password change failed for {user}: {str(e)}")
            # return False
        
    