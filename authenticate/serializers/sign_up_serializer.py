
from rest_framework import serializers
from authenticate.models import User
from authenticate.utils.OTP import OTP
from authenticate.utils.password_history import PasswordManager
from authenticate.utils.role import Role
from utils.encryption_serializer import ModelBaseEncryptedSerializer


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
        
        if User.objects.filter(username = data["username"]).exists():
            raise serializers.ValidationError(
              {"error" : "User with this username already Exsist"}  
            )
        return True
    
    def validate_user_password(self, password : str):
        
        if not PasswordManager.validate_new_password(password):
            raise serializers.ValidationError({
                'error': "Your password must include: at least 8 characters with a mix of uppercase and lowercase letters, numbers, and special symbols"})
        return True
        
    def verify_otp (self, email, code):
        print(code)
        verify,msg = OTP.check_OTP(email=email, purpose="signup", code=code)
        if not verify :
            raise serializers.ValidationError({"error": msg})
        else:
            return verify
        
    def create(self, validated_data):
        role = validated_data.pop('role')
        # create user
        user = User.objects.create_user(**validated_data)
        Role.set_role(user, role)
        return user
    