from rest_framework import serializers
from authenticate.models import User
from authenticate.serializers.user_info_serializer import UserInfoSerializer
from profiles.models import  profiles
from utils.status import Status
from resq_maps.models import resqPlaces

class UserStatusSerializer(serializers.Serializer):
    status = serializers.CharField(required=False)
    last_location = serializers.SerializerMethodField(required=False)
    
    def get_last_location(self, obj):
        place = resqPlaces.find_one( {"_id" : obj["last_location"]})["display_name"]
        if not place:
            return None
        return place

class SaftySerializer(serializers.Serializer):
    user_id = serializers.IntegerField(
        required=False,
        write_only = True)
    user = serializers.SerializerMethodField(required = False)
    my_safty = serializers.ListField(
        required=False,
        child = serializers.IntegerField())
    photo_url = serializers.CharField(required=False)
    status = serializers.CharField(required=False)
    
    
    def get_user(self, obj):
        user = User.objects.get(pk= obj["user_id"])
        data = UserInfoSerializer(user).data
        data.pop("phone_number")
        return data
    
    def add_to_my_safty(self, user, validated_data):
        print(validated_data)
        profile = profiles.add_to_my_safty(user_id=user,data=validated_data)
        if not profile :
            raise serializers.ValidationError({"error": "Profile Not Found"},code=Status.NOT_FOUND)
        
        return profile
    
    def remove_from_my_safty(self, user, validated_data):
        print(validated_data)
        profile = profiles.remove_from_my_safty(user_id=user,data=validated_data)
        if not profile :
            raise serializers.ValidationError({"error": "Profile Not Found"},code=Status.NOT_FOUND)
        
        return profile
    
    def mark_status(self, user, validated_data):
        
        profile = profiles.update(
            filter = {"user_id": user},
            updated_data = {"$set": validated_data})
        if not profile :
            raise serializers.ValidationError({"error": "Profile Not Found"},code=Status.NOT_FOUND)
        return profile