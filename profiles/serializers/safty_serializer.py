from rest_framework import serializers
from authenticate.models import User
from authenticate.serializers.user_info_serializer import UserInfoSerializer
from profiles.models import  profiles
from utils.status import Status
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from resq_alerts.models.alert_model import resqAlerts

class UserStatusSerializer(serializers.Serializer):
    status = serializers.CharField(required=False)
    last_location = serializers.SerializerMethodField(required=False, allow_null = True)
    
    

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
    last_location = serializers.SerializerMethodField(required=False, allow_null = True)
    
    def get_last_location(self, obj):
        location = obj["location"]
        if not location :
            return None
        else :
            address = ','.join(location["display_name"].split(',')[:2])
            coordinates  = location["coordinates"]
            return {
                "address": address,
                "lat": coordinates[0],
                "lon" : coordinates[1],}
        
    
  
    
    def get_user(self, obj):
        print(obj["user_id"])
        user = User.objects.get(pk= obj["user_id"])
        data = UserInfoSerializer(user).data
        data.pop("phone_number")
        data.pop("email")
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
        
        query_filter = {"location._id": profile["location"]["_id"]}

# Only add damaged_users condition if status is not "Unsafe"
        if validated_data["status"] != "Unsafe":
            query_filter["damaged_users"] = {"$gt": 0}

# Determine increment value
        increment_value = 1 if validated_data["status"] == "Unsafe" else -1

# Update alerts
        resqAlerts.update_all(
            query_filter,
            {"$inc": {"damaged_users": increment_value}})
        layer = get_channel_layer()
        async_to_sync(layer.group_send)(
                    "emergency_alerts" ,
                    {"type" : "get_alerts",
                    "data" :"New Alert!"})
        if not profile :
            raise serializers.ValidationError({"error": "Profile Not Found"},code=Status.NOT_FOUND)
        return profile