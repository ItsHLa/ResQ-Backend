from django.conf import settings
from rest_framework import serializers
from authenticate.models import User
from authenticate.serializers import UserInfoSerializer
from mongo_utils.object_id_field import ObjectIdField
from django.core.files.storage import default_storage

from utils.encryption_helper import EncryptorHelper
from utils.status import Status
from .models import  profiles
from utils.encryption_serializer import SerializerBaseEncryptedSerializer

class ProfileSerializer(SerializerBaseEncryptedSerializer):
    id = ObjectIdField(source="_id", required=False)
    user = serializers.SerializerMethodField(required=False)
    profile_pictures = serializers.ListField(required=False)
    blood_type = serializers.CharField(required=False)
    chronic_diseases = serializers.ListField(required=False)
    chronic_medications = serializers.ListField(required=False)
    skills = serializers.ListField(required=False)
    is_marked_safe = serializers.BooleanField(required=False)
    my_safty = serializers.ListField(
        required=False,
        child = serializers.IntegerField ())
        
    def update_profile(self, user, validated_data, **kwarg):
        profile = profiles.update(
            filter = {"user_id": user},
            updated_data = {"$set": validated_data})
        
        if not profile :
            raise serializers.ValidationError({"error": "Profile Not Found"},code=Status.NOT_FOUND)
        
        return profile
    
    def add_my_safty(self, user, validated_data):
        print(validated_data)
        profile = profiles.add_my_safty(user_id=user,data=validated_data)
        if not profile :
            raise serializers.ValidationError({"error": "Profile Not Found"},code=Status.NOT_FOUND)
        
        return profile
    
    def mark_safe(self, user, validated_data):
        profile = profiles.update(
            filter = {"user_id": user},
            updated_data = {"$set": validated_data})
        if not profile :
            raise serializers.ValidationError({"error": "Profile Not Found"},code=Status.NOT_FOUND)
        
        return profile
        
    def get_user(self, obj):
        try:
            user = User.objects.get(id=obj['user_id'])
            return UserInfoSerializer(user).data
        except User.DoesNotExist:
            return None

class ProfilePhotoSerializer(serializers.Serializer):
    profile_pictures = serializers.ListField(read_only=True)
    photo = serializers.ImageField(write_only = True)
    
    def update_photo(self, user, validated_data, **kwarg):
        file_path = default_storage.save(f"profile/user_{user}.jpg", validated_data['photo'])
        file_url = EncryptorHelper().encrypt_data(f"{settings.MEDIA_URL}{file_path}")
        profile = profiles.update(
            filter = {"user_id" : user},
            updated_data={"$push" : {"profile_pictures" : file_url}})
        if not profile :
            raise serializers.ValidationError({"error": "Profile not found"})
        return profile
        
class EmergencyInfoSerializer(SerializerBaseEncryptedSerializer):
    skills = serializers.ListField()

    
    def update(self, instance, validated_data, **kwarg):
        profiles.update(
            filter = {"_id": instance["_id"]},
            updated_data = {"$set": validated_data}
        )
        instance.update(validated_data)
        return instance

class GetTeamSkillsSerializer(SerializerBaseEncryptedSerializer):
    id = ObjectIdField(source="_id", required=False)
    team_name = serializers.CharField()
    core_function = serializers.CharField()

# choices=["First Responders", "Medical Team", "Logistics Team", "Communication Team", "Engineering Team", "Community Outreach", ]

class SaftySerializer(serializers.Serializer):
    
    profile  = serializers.SerializerMethodField()
    
    def get_profile(self, obj):
        id = obj["my_safty"]
        return ProfileSerializer()

