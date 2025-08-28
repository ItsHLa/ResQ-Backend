from rest_framework import serializers
from .models import resqPlaces
from profiles.models import profiles

class SuggestPathSerializer(serializers.Serializer):
    lat = serializers.FloatField()
    lon = serializers.FloatField()

class ClosestPathSerializer(serializers.Serializer):
    start = serializers.DictField(child = serializers.FloatField())
    end = serializers.DictField(child = serializers.FloatField())
    
class LocationTrackingSerializer(serializers.Serializer):
    lon = serializers.FloatField()
    lat = serializers.FloatField()
    
    def create(self, validated_data):
        
        lat = validated_data["lat"]
        lon = validated_data["lon"]
        print(validated_data)
        
        place=None
        place = resqPlaces.find_in_db(lat,lon)
        if not place:
            print("NOT FOUND DB")

            place = resqPlaces.get_from_api(lat,lon)
            
        profiles.update(
            {"user_id" : validated_data["user_id"]},
            {"$set" : {"location" :{
                "_id" : place["_id"],
                "coordinates" : place["coordinates"],
                "display_name" : place["display_name"]
            } }})
        print(id)
        return place


    
