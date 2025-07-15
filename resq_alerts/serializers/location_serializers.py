from rest_framework import serializers
from mongo_utils.object_id_field import ObjectIdField
from utils.encryption_serializer import SerializerBaseEncryptedSerializer
from .reporter_serializers import ReporterSerializer
from .team_serializers import TeamSerializer
from resq_alerts.models.alert_model import TeamStatus
from resq_alerts.models.resq_report_model import resqReports

class AlertLocationSerializer(serializers.Serializer):
    lon = serializers.FloatField()
    lat = serializers.FloatField()
    emergency_type = serializers.ListField(
        child=serializers.ChoiceField(choices=[
            "Safe", "Injured", "Medical Emergency", 
            "Missing Person", "Collapsed Building", 
            "Trapped", "Fire Aftershock"
        ])
    )

class LocationSerializer(SerializerBaseEncryptedSerializer):
    id = ObjectIdField(source="_id",required=False)
    location = serializers.SerializerMethodField(required=False)
    danger_level = serializers.SerializerMethodField(required=False)
    team_status = serializers.SerializerMethodField(required=False)
    tags = serializers.ListField(required=False)
    team = serializers.ListField(child=TeamSerializer(), required=False)
    damaged_users = serializers.SerializerMethodField(required=False)
    updated_at = serializers.DateTimeField(required=False)
    
    def get_damaged_users(self, obj):
        return len(list(resqReports.find({"location_id" : obj["location"]["_id"]})))
    
    def get_danger_level(self, obj):
        status = obj["status"]
        if status == 0:
            return "Safe"
        
        avg = obj["avg_danger"]
        if avg <= 1.5:
            return "Low"
        elif 1.5 < avg <= 2.5:
            return "Moderate"
        return "Critical"
    
    def get_team_status(self, obj):
        
        return TeamStatus(obj["status"]).name.replace("_", " ").title()
    
    def get_location(self, obj):
        location = obj["location"]
        distance = obj["distance"]
        return {
            "id": str(location["_id"]),
            "lat": location["coordinates"][0],
            "lon": location["coordinates"][1],
            "address": location["display_name"],
            "distance": distance
        }