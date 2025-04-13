from rest_framework import serializers
from .models import AlertManager
from mongo_utils.object_id_field import ObjectIdField

class LocationSeriaizer(serializers.Serializer):
    lon = serializers.CharField()
    lat = serializers.CharField()
    severity = serializers.ChoiceField(choices=["High", "Low", "Medium"])
    
    def create(self, validated_data):
        return AlertManager.create_or_update(validated_data)

class GetLocationSeriaizer(serializers.Serializer):
    id = ObjectIdField(source="_id",required = False)
    lat = serializers.CharField()
    lon = serializers.CharField()
    avg_danger = serializers.CharField()
    team_status = serializers.SerializerMethodField()
    total_damaged_users = serializers.SerializerMethodField()
    def get_team_status(self,obj):
        return AlertManager.get_team_status(obj["team_status"])
    
    def get_total_damaged_users(self,obj):
        return len(obj["damaged_users"])
    
class TeamStatusSerializer(serializers.Serializer):
    team_status = serializers.ChoiceField(choices=[
        "Done",
        "Arrived",
        "None",
        "Need Support"
    ])