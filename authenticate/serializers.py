import re
from rest_framework import serializers
from django.shortcuts import get_object_or_404
from authenticate.models import User
from authenticate.utils.password_history import PasswordManager
from authenticate.utils.role import Role

class UserSerializer(serializers.ModelSerializer):
    
    class Meta :
        model = User
        fields = ("username" , "email", "phone_number")
    
    def update(self, instance, validated_data):
        return User.objects.update_user(instance,validated_data)

class SignUpSerializer(serializers.ModelSerializer):
    phone_number = serializers.CharField(required = True)
    otp = serializers.CharField(max_length=6)
    
    class Meta:
        model = User
        fields = ("username", "email", "phone_number", "password" , "otp")
    
    def check_otp (self, otp, code):
        if otp.is_expired():
            otp.delete()
            raise serializers.ValidationError({'msg' : "Your otp is expired"})
            # check if code is correct
        if not otp.is_correct(code):
            otp.delete()
            raise serializers.ValidationError({'msg' : "Your otp is incorrect"})

    
    def create(self, validated_data):
        # create user
        user = User.objects.create(
            username = validated_data['username'],
            email = validated_data['email'],
            phone_number = validated_data['phone_number'],
            password = validated_data['password'],
        )
        Role.set_role(user, 'user')
        return user
    
class LoginSerializer(serializers.Serializer):
    method = serializers.CharField(max_length = 50)
    password = serializers.CharField(max_length = 10)
    
    def password_isvalid(self, user, password):
        if not user.check_password(password):
            raise serializers.ValidationError({'msg' : 'password dose not match.'})
        return True
 
    
    def loginMethod(self,login_method):
        
        phone_pattern = re.compile(r"^\+?(\d{1,3})?[-.\s]?(\(?\d{1,4}\)?)?[-.\s]?\d{1,4}[-.\s]?\d{1,4}[-.\s]?\d{1,9}$")
        email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')

        if phone_pattern.search(login_method):
            return 'phone_number'
        elif email_pattern.search(login_method):
            return 'email'
        else: return 'Invalid'
        
    def getUserByMethod(self, method, login_method):
        field_map = {
            'phone_number': 'phone_number',
            'email': 'email',
        }

        # Check if method is valid
        if method not in field_map:
            raise serializers.ValidationError({ "msg" : 'You can only register by email or phone number.'})

        # Fetch user based on the specified field
        lookup_field = field_map[method]
        try:
            user = User.objects.get(**{lookup_field: login_method})
        except User.DoesNotExist:
            raise serializers.ValidationError({"msg" : f"User with this {method} does not exist."})

        return user
                  
class LogOutSerializer(serializers.Serializer):
    refresh = serializers.CharField()
    
class ChangePasswordSerializer(serializers.Serializer):
    current = serializers.CharField()
    new = serializers.CharField()
    
    def change_password(self, user, validated_data):
        
        if  PasswordManager.check_lock(user):
            raise serializers.ValidationError({'msg' : 'Can not changr password until 30 days.'})
        if not user.check_password(validated_data["current"]):
            raise serializers.ValidationError({'msg' : 'current password dose not match.'})
        if not PasswordManager.check_password_history(user,validated_data['new']):
            raise serializers.ValidationError({'msg' : 'Can not use your past 5 passwords.'})
        
            
        return PasswordManager.change_password(user=user , new=validated_data['new'])

class GenerateOTPSerializer(serializers.Serializer):
    email = serializers.CharField(max_length = 50)
    