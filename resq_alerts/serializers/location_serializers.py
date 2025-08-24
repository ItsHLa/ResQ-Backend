from rest_framework import serializers
from mongo_utils.object_id_field import ObjectIdField
from utils.encryption_serializer import SerializerBaseEncryptedSerializer
from .team_serializers import TeamSerializer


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
    danger_level = serializers.CharField(required=False)
    team_status = serializers.CharField(required=False)
    tags = serializers.ListField(required=False)
    num_members = serializers.IntegerField()
    team = serializers.ListField(child = TeamSerializer(required=False),required=False )
    damaged_users = serializers.IntegerField(required=False)
    total_count = serializers.IntegerField(required=False)
    updated_at = serializers.DateTimeField(required=False)
        
    def get_location(self, obj):
        location = obj["location"]
        distance = obj["distance"]
        result = location["name"]
        if(result == ''):
            result = (location["address"]["city"])
        
        return {
            "id": str(location["_id"]),
            "lat": location["coordinates"][0],
            "lon": location["coordinates"][1],
            "address": result,
            "distance": distance
        }
 