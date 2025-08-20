from authenticate.models import User
from utils.encryption_serializer import ModelBaseEncryptedSerializer
from rest_framework import serializers
from django.utils.timesince import timesince

class UserInfoSerializer(ModelBaseEncryptedSerializer):
    ENCRYPTED_FIELDS = ["first_name", "last_name", "email", "phone_number"]
    
    role = serializers.SerializerMethodField()
    last_seen = serializers.SerializerMethodField()
    is_online = serializers.SerializerMethodField()
    
    class Meta :
        model = User
        fields = ("id", "first_name", "last_name", "username", "email", "phone_number", "role", "last_seen", "is_online")
        extra_kwargs = {
            "first_name" : {"required" : False},
            "last_name" : {"required" : False},
            "username" : {"required" : False},
            "email" : {"required" : False},
            "phone_number" : {"required" : False},
        }
        
    def get_is_online(self, obj):
        if not obj.last_seen:
            return False
        from django.utils import timezone
        from datetime import timedelta
        return (timezone.now() - obj.last_seen) < timedelta(minutes=5)
    
    def get_last_seen(self, obj):
        if obj.last_seen:
            return  timesince(obj.last_seen) + ' ago'
        return 'Never' 
     
    def get_role(self, obj):
        return obj.get_roles()
        
    def validate_data(self,instance,validated_data):
        keys = list(validated_data.keys())
        if "email" in keys and User.objects.filter(email = validated_data["email"]).exclude(email = instance.email).exists():
            raise serializers.ValidationError(
              {"error" : "User with this email already Exsist"}  
            )
        
        if  "phone_number" in keys and User.objects.filter(phone_number = validated_data["phone_number"]).exclude(phone_number = instance.phone_number).exists():
            raise serializers.ValidationError(
              {"error" : "User with this phone number already Exsist"}  
            )
        
        if  "username" in keys and User.objects.filter(username = validated_data["username"]).exclude(username = instance.username).exists():
            raise serializers.ValidationError(
              {"error" : "User with this username already Exsist"}  
            )
        return True
    
    def update(self, instance, validated_data):
        return User.objects.update_user(instance,validated_data)

