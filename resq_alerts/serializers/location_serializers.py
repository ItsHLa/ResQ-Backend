from rest_framework import serializers
from mongo_utils.object_id_field import ObjectIdField
from utils.encryption_serializer import SerializerBaseEncryptedSerializer
from utils.open_street_api import NominatimReverse
from .team_serializers import TeamSerializer
from resq_alerts.models.resq_report_model import resqReports
from resq_maps.models import resqPlaces
from profiles.models import profiles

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
    team = serializers.ListField(child=TeamSerializer(), required=False)
    damaged_users = serializers.SerializerMethodField(required=False)
    updated_at = serializers.DateTimeField(required=False)
    
    def get_damaged_users(self, obj):
        return resqReports.get_damage_user(obj["location"]["_id"])
    
    # def get_team_status(self, obj): 
    #     return TeamStatus(obj["status"]).name.replace("_", " ").title()
    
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
        
class LocationTrackingSerializer(serializers.Serializer):
    lon = serializers.FloatField()
    lat = serializers.FloatField()
    
    def create(self, validated_data):
        lat = round(validated_data["lat"],7)
        lon = round(validated_data["lon"],7)
        
        place=None
        place = resqPlaces.find_in_db(lat,lon)
        if not place:
            print("NOT FOUND DB")
            place = resqPlaces.get_from_api(lat,lon)
            
        profiles.update(
            {"user_id" : validated_data["user_id"]},
            {"$set" : {"last_location" : place["_id"]}})
        print(id)
        return place