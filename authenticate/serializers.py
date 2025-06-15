from venv import logger
from django.utils import timezone
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from authenticate.models import User
from authenticate.utils.OTP import OTP, OTPManager
from authenticate.utils.password_history import PasswordManager
from authenticate.utils.role import Role
from utils.encryption_serializer import ModelBaseEncryptedSerializer, SerializerBaseEncryptedSerializer
from utils.status import Status
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str

class UserInfoSerializer(ModelBaseEncryptedSerializer):
    ENCRYPTED_FIELDS = ["first_name", "last_name", "email", "phone_number"]
    class Meta :
        model = User
        fields = ( "first_name", "last_name", "username", "email", "phone_number")
        extra_kwargs = {
            "first_name" : {"required" : False},
            "last_name" : {"required" : False},
            "username" : {"required" : False},
            "email" : {"required" : False},
            "phone_number" : {"required" : False},
        }
        
    def update(self, instance, validated_data):
        return User.objects.update_user(instance,validated_data)

class SignUpSerializer(ModelBaseEncryptedSerializer):
    ENCRYPTED_FIELDS = ["first_name", "last_name", "email", "phone_number"]
    phone_number = serializers.CharField(required = True)
    otp = serializers.CharField(max_length=6)
    
    class Meta:
        model = User
        fields = ("first_name","last_name","username", "email", "phone_number", "password" , "otp")
    
    def validate_data(self, data):
        if User.objects.filter(email = data["email"]).exists():
            raise serializers.ValidationError(
              {"error" : "User with this email already Exsist"}  
            )
        if User.objects.filter(phone_number = data["phone_number"]).exists():
            raise serializers.ValidationError(
              {"error" : "User with this phone number already Exsist"}  
            )
        return True
    def validate_user_password(self, password : str):
        
        if not PasswordManager.validate_new_password(password):
            raise serializers.ValidationError({
                'error': "Your password must include: at least 8 characters with a mix of uppercase and lowercase letters, numbers, and special symbols"})
        return True
        
    def verify_otp (self, email, code):
        
        verify,msg = OTP.objects.verify(email=email,code=code,purpose="signup")
        if not verify:
            raise serializers.ValidationError(msg)
        else:
            return verify
        
 
    def create(self, validated_data):
        role = validated_data.pop('role')
        # create user
        user = User.objects.create_user(**validated_data)
        Role.set_role(user, role)
        return user
    
class LoginSerializer(SerializerBaseEncryptedSerializer):
    ENCRYPTED_FIELDS = ["email"]
    email = serializers.EmailField()
    password = serializers.CharField()
    
    
    def password_isvalid(self, user : User, password):
        print(password)
        print(PasswordManager.validate_new_password(password))
        if not PasswordManager.validate_new_password(password):
            raise serializers.ValidationError({'error': "Your password must include: at least 8 characters with a mix of uppercase and lowercase letters, numbers, and special symbols"})
        if not user.check_password(password):
            raise serializers.ValidationError({'error' : 'password dose not match.'})
        return True
    
    def email_exists(self, email):
        """Check if the email is already registered."""
        user = User.objects.filter(email=email).first()
        return user
                  
class LogOutSerializer(serializers.Serializer):
    refresh = serializers.CharField()
    
class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True,required=True)
    new_password = serializers.CharField(write_only=True,required=True)

    def validate_password(self, user, validated_data):
        """Main validation logic"""
        new_password = validated_data['new_password']
        
        # 1. Check password complexity
        if not PasswordManager.validate_new_password(new_password):
            raise serializers.ValidationError({
                'new_password': "Your password must include: at least 8 characters with a mix of uppercase and lowercase letters, numbers, and special symbols"},code=Status.BAD_REQUEST)
            
        # 2. Verify current password
        if not user.check_password(validated_data['current_password']):
            raise serializers.ValidationError({
                'error': 'The current password is incorrect'
            },code=Status.BAD_REQUEST)
            
        # 3. Check password change frequency
        if PasswordManager.check_lock(user):
            raise serializers.ValidationError({
                'error': 'Password cannot be changed more than once every 30 days'
            },code=Status.BAD_REQUEST)
            
        # 4. Check password history
        if PasswordManager.is_password_in_history(user, new_password):
            raise serializers.ValidationError({
                'error': 'Cannot reuse any of your last 5 passwords'
            },code=Status.BAD_REQUEST)
            
        return True

    def save(self, user, new_password):
        """Update password after validation"""
        try:
            value = User.objects.change_password(user, new_password)
            return value 
        except Exception as e:
            # logger.error(f"Password change failed for {user}: {str(e)}")
            return False

class GenerateOTPSerializer(SerializerBaseEncryptedSerializer):
    ENCRYPTED_FIELDS = [ "email"]
    email = serializers.CharField(max_length = 50)
    
    def create(self, validated_data):
        
        return OTP.objects.create(
            purpose = validated_data["purpose"],
            email = validated_data["email"],
            expiry= timezone.now()+timezone.timedelta(minutes=7))
        
       
    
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
        print(email)
        valid, msg = OTP.objects.verify(
            email = email,
            purpose = "reset",
            code = validated_data["otp"])
        
        if not valid:
            raise  serializers.ValidationError(msg, code=Status.BAD_REQUEST)
        
        user = User.objects.get(email = email)
        
        try:
            value = User.objects.change_password(user, validated_data["new_password"])
            return value 
        except Exception as e:
            logger.error(f"Password change failed for {user}: {str(e)}")
            return False
        
    