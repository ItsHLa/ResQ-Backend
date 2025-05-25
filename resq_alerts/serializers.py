import json
from rest_framework import serializers
from resq_maps.models import PlacesManager
from utils.encryption_serializer import SerializerBaseEncryptedSerializer

from .models import resqAlerts, DangerLevel, TeamStatus
from mongo_utils.object_id_field import ObjectIdField

class LocationInfoSerializer(serializers.Serializer):
    id = ObjectIdField(source="_id")
    coordinates = serializers.ListField()
    display_name = serializers.CharField()

class GetAlertLocationSerializer(serializers.Serializer):
    lon = serializers.CharField()
    lat = serializers.CharField()
    emergency_type = serializers.ChoiceField(choices=["safe" , "other", "injured", "medical_emergency", "missing_person", "collapsed_building", "trapped", "fire_aftershock", "need_rescue"])

class LocationSerializer(SerializerBaseEncryptedSerializer):
    ENCRYPTED_FIELDS = ["emergency_type","tags"]
    
    user = serializers.JSONField(required = False)
    emergency_type = serializers.CharField(required = False)
    tags = serializers.ListField(required = False)
    danger_level = serializers.IntegerField(required = False)
    location = LocationInfoSerializer(required = False)
    
    def create(self, validated_data):
        return resqAlerts.create_alert(validated_data)

class GetLocationSeriaizer(SerializerBaseEncryptedSerializer):
    id = ObjectIdField(source="_id")
    location = serializers.SerializerMethodField()
    danger_level = serializers.SerializerMethodField()
    team_status = serializers.SerializerMethodField()
    tags = serializers.ListField()
    damaged_users = serializers.IntegerField()
    
    def get_danger_level(self,obj):
        rounded = round(obj["avg_danger"])
        categories = {
        1: "safe",
        2: "low",
        3: "moderate",
        4: "high",
        5: "critical"}
        return categories.get(rounded,"UnKnown")
    
    def get_team_status(self,obj):
        return TeamStatus(obj["status"]).name.replace("_", " ").title()
    
    def get_location(self, obj):
        location = obj["location"]
        distance = obj["distance"]
        return {
            "id" : str(location["_id"]),
            "lat" : location["coordinates"][1],
            "lon" : location["coordinates"][0],
            "address" : location["display_name"],
            "distance" : distance
        }
    
    
class TeamStatusSerializer(serializers.Serializer):
    id = ObjectIdField(source="_id",required = False)
    status = serializers.ChoiceField(choices=[
       "Area Handled",
        "On Site",
        "Assistance Required",
        "No Team on Site"
    ])
    
    def update_status(self, data):
        data["status"] = TeamStatus[data["status"].upper().replace(" ","_")].code
        return resqAlerts.update_team_status(data = data)
        
    