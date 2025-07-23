from django.conf import settings
from rest_framework import serializers
from authenticate.models import User
from authenticate.serializers import UserInfoSerializer
from mongo_utils.object_id_field import ObjectIdField
from django.core.files.storage import default_storage

from utils.encryption_helper import EncryptorHelper
from utils.img_bb_helper import IMGBBHelper
from utils.status import Status
from profiles.models import  profiles
from utils.encryption_serializer import SerializerBaseEncryptedSerializer

class ProfileSerializer(SerializerBaseEncryptedSerializer):
    id = ObjectIdField(source="_id", required=False)
    user = serializers.SerializerMethodField(required=False)
    photo_url = serializers.CharField(required=False)
    blood_type = serializers.CharField(required=False)
    chronic_diseases = serializers.ListField(required=False)
    chronic_medications = serializers.ListField(required=False)
    skills = serializers.ListField(required=False)

        
    def update_profile(self, user, validated_data, **kwarg):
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
    
    def post_photo(self, user, validated_data, **kwarg):
        
        data = IMGBBHelper.post(validated_data['photo'])
        
        profile = profiles.update(
            filter = {"user_id" : user},
            updated_data={
                "$set" : {
                    "photo_url" : data["url"],
                    "delete_photo_url" : data["delete_url"]
                    }})
        if not profile :
            raise serializers.ValidationError({"error": "Profile not found"})
        return data["url"]
    
   
    

