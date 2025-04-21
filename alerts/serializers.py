import threading
from rest_framework import serializers
from .models import AlertManager
from mongo_utils.object_id_field import ObjectIdField

class LocationSeriaizer(serializers.Serializer):
    id = ObjectIdField(source="_id",required = False)
    lon = serializers.CharField()
    lat = serializers.CharField()
    severity = serializers.ChoiceField(choices=["High", "Low", "Medium"])
    user_id = serializers.CharField(required = False)
    location = serializers.DictField(required=False)
    
    def create(self, validated_data):
        alert = AlertManager.create_or_update(validated_data)
        return alert

class GetLocationSeriaizer(serializers.Serializer):
    id = ObjectIdField(source="_id",required = False)
    lat = serializers.CharField()
    lon = serializers.CharField()
    location = serializers.DictField()
    avg_danger = serializers.CharField()
    team_status = serializers.SerializerMethodField()
    total_damaged_users = serializers.SerializerMethodField()
    def get_team_status(self,obj):
        return AlertManager.get_team_status(obj["team_status"])
    
    def get_total_damaged_users(self,obj):
        return len(obj["damaged_users"])
    
class TeamStatusSerializer(serializers.Serializer):
    team_status = serializers.ChoiceField(choices=[
       "Area Handled",
        "On Site",
        "Assistance Required",
        "No Team on Site"
    ])