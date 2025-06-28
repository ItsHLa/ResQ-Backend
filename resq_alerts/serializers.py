from rest_framework import serializers

from utils.encryption_serializer import SerializerBaseEncryptedSerializer

from .models import resqAlerts,  TeamStatus
from mongo_utils.object_id_field import ObjectIdField

class LocationInfoSerializer(serializers.Serializer):
    id = ObjectIdField(source="_id")
    coordinates = serializers.ListField()
    display_name = serializers.CharField()

class GetAlertLocationSerializer(serializers.Serializer):
    lon = serializers.CharField()
    lat = serializers.CharField()
    emergency_type = serializers.ListField(child=
                        serializers.ChoiceField(choices=
                            ["Safe" , "Injured", "Medical Emergency", "Missing Person", "Collapsed Building", "Trapped", "Fire Aftershock"]))

class LocationSerializer(SerializerBaseEncryptedSerializer):
    ENCRYPTED_FIELDS = ['tags', 'emergency_type']
    
    user = serializers.JSONField(required = False)
    emergency_type = serializers.ListField(child=serializers.CharField(required = False),required = False)
    tags = serializers.ListField(required = False)
    danger_level = serializers.FloatField(required = False)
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
    updated_at = serializers.DateTimeField()
    def get_danger_level(self,obj):
        status = obj["status"]
        if status == 0:
            return "Safe"
        else:
            avg = obj["avg_danger"]
            if  avg <= 1.5:
                return "Low"
            elif 1.5 < avg <= 2.5:
                return "Moderate"
            else:
                return "Critical"

    
    def get_team_status(self,obj):
        return TeamStatus(obj["status"]).name.replace("_", " ").title()
    
    def get_location(self, obj):
        location = obj["location"]
        distance = obj["distance"]
        return {
            "id" : str(location["_id"]),
            "lat" : location["coordinates"][0],
            "lon" : location["coordinates"][1],
            "address" : location["display_name"],
            "distance" : distance
        }
    
    
class TeamStatusSerializer(serializers.Serializer):
    id = serializers.CharField()
    status = serializers.ChoiceField(choices=[
       "Area Handled",
        "On Site",
        "Assistance Required",
        "No Team on Site"
    ])
    
    def set_status(self, data):
        return resqAlerts.update_team_status(data)
    