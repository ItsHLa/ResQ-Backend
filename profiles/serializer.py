from django.conf import settings
from rest_framework import serializers
from authenticate.models import User
from authenticate.serializers import UserSerializer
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

    def update(self, instance, validated_data, **kwarg):
        profiles.update(
            filter = {"_id": instance["_id"]},
            updated_data = {"$set": validated_data}
        )
        instance.update(validated_data)
        return instance
    
    def get_user(self, obj):
        try:
            user = User.objects.get(id=obj['user_id'])
            return UserSerializer(user).data
        except User.DoesNotExist:
            return None

    
    
class ProfilePhotoSerializer(serializers.Serializer):
    photo = serializers.ImageField()
    
    def update(self, instance, validated_data, **kwarg):
        file_path = default_storage.save(f"profile/user_{instance["user_id"]}.jpg", validated_data['photo'])
        file_url = f"{settings.MEDIA_URL}{file_path}"
        profiles.update(
            filter = {"user_id" : instance["user_id"]},
            updated_data={"$push" : {"profile_pictures" : file_url}})
        instance.update(validated_data)
        return instance
    
     

