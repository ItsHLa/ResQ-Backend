from django.conf import settings
from rest_framework import serializers
from authenticate.models import User
from authenticate.serializers import UserInfoSerializer
from mongo_utils.object_id_field import ObjectIdField
from django.core.files.storage import default_storage
from .models import  profiles

class ProfileSerializer(serializers.Serializer):
    id = ObjectIdField(source="_id", required=False)
    user = serializers.SerializerMethodField(required=False)
    profile_pictures = serializers.ListField(required=False)
    blood_type = serializers.CharField(required=False)
    chronic_diseases = serializers.ListField(required=False)
    chronic_medications = serializers.ListField(required=False)
    skills = serializers.ListField(required=False,child = serializers.DictField())
    national_id = serializers.CharField(required = False)
    
    def validate(self, data):
        if {} :
            raise serializers.ValidationError("You must upload at least one file.")
        return data
    
    def update(self, instance, validated_data, **kwarg):
        # id = validated_data.pop("_id")
        profiles.update(
            filter = {"_id": instance["_id"]},
            updated_data = {"$set": validated_data}
        )
        instance.update(validated_data)
        return instance
    
    def get_user(self, obj):
        try:
            user = User.objects.get(id=obj['user_id'])
            return UserInfoSerializer(user).data
        except User.DoesNotExist:
            return None

class ProfilePhotoSerializer(serializers.Serializer):
    profile_pictures = serializers.ListField(read_only=True)
    photo = serializers.ImageField(write_only = True)
    
    def update(self, instance, validated_data, **kwarg):
        file_path = default_storage.save(f"profile/user_{instance["user_id"]}.jpg", validated_data['photo'])
        file_url = f"{settings.MEDIA_URL}{file_path}"
        profiles.update(
            filter = {"user_id" : instance["user_id"]},
            updated_data={"$push" : {"profile_pictures" : file_url}})
        instance.update(validated_data)
        return instance
        
class EmergencyInfoSerializer(serializers.Serializer):
    skills = serializers.ListField(child = serializers.DictField())
    national_id = serializers.CharField(required = False)
    
    def update(self, instance, validated_data, **kwarg):
        profiles.update(
            filter = {"_id": instance["_id"]},
            updated_data = {"$set": validated_data}
        )
        instance.update(validated_data)
        return instance
    
# choices=["First Responders", "Medical Team", "Logistics Team", "Communication Team", "Engineering Team", "Community Outreach", ]