from rest_framework import serializers
from utils.encryption_serializer import BaseEncryptedSerializer

from .models import AlertManager, DangerLevel, TeamStatus
from mongo_utils.object_id_field import ObjectIdField

class LocationSeriaizer(BaseEncryptedSerializer):
    lon = serializers.FloatField()
    lat = serializers.FloatField()
    emergency_type = serializers.ChoiceField(choices=["safe" , "other", "injured", "medical_emergency", "missing_person", "collapsed_building", "trapped", "fire_aftershock", "need_rescue"])
    user_id = serializers.CharField(required = False)
    location = serializers.DictField(required=False)
    
    def create(self, validated_data):
        danger_level = DangerLevel[validated_data["emergency_type"].upper()]
        validated_data["danger_level"] = danger_level.code
        validated_data["tags"] = danger_level.teams
        return AlertManager.create_alert(validated_data)

class GetLocationSeriaizer(BaseEncryptedSerializer):
    id = ObjectIdField(source="_id")
    coordinates = serializers.ListField()
    location = serializers.DictField()
    danger_level = serializers.SerializerMethodField()
    team_status = serializers.SerializerMethodField()
    tags = serializers.ListField()
    distance = serializers.CharField()
    count = serializers.IntegerField()
    total_damaged_users = serializers.SerializerMethodField()
    
    
    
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
    
    def get_total_damaged_users(self,obj):
        return len(obj["info"])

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
        return AlertManager.update_team_status(data = data)
        
    