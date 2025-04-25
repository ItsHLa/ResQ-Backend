from rest_framework import serializers
from authenticate.models import UserManager , User
from authenticate.serializers import UserSerializer
from mongo_utils.object_id_field import ObjectIdField
from .models import  profiles


class ProfileSerializer(serializers.Serializer):
    id = ObjectIdField(source="_id",required = False)
    user = serializers.SerializerMethodField(required = False)
    photo = serializers.URLField(required = False)
    blood_type = serializers.CharField(required = False)
    chronic_diseases = serializers.ListField(child = serializers.CharField(), required = False)
    chronic_medications = serializers.ListField(child = serializers.CharField(), required = False)
    
    def update(self, instance, validated_data, **kwarg):
        profiles.update(instance["user_id"], validated_data)
        instance.update(validated_data)
        return instance
    
    def get_user(self, obj):
        try:
            user = User.objects.get(id = obj['user_id'])
            return UserSerializer(user).data
        except User.DoesNotExist:
            return None
        
    def get_photo(self, obj):
            photo = profiles.find({"photo" : obj['photo']})
            return photo.file_name