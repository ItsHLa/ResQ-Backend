import logging
from bson import ObjectId
from resq_alerts.serializers.alert_serializers import AlertSerializer
from utils.firebase import FireBase
from utils.open_street_api import NominatimReverse
from utils.usgs_helper import SyriaEarthquakeFetcher
from profiles.models import profiles
from .models import resqAlerts, resqEmergency
from resq_maps.models import resqPlaces
logger = logging.getLogger("celery")

from celery import shared_task
from django.core.cache import cache

from resq_alerts.serializers import  LocationSerializer
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync 

@shared_task
def create_report(data, user):
    lat=round(data.pop("lat"),7) 
    lon= round(data.pop("lon"),7)

    key = f"{lat}_{lon}"
    cache_key = cache.get(key)
    place = None
    id = None
    
    if cache_key:
        print("place found cache")
        id = cache_key
        place = resqPlaces.find_one({"_id" : ObjectId(cache_key)})
    else:
            print({
                "lat":f"{lat}",
                "lon":f"{lon}"
            })
            # Try to find existing place
            place = resqPlaces.find_one(query={
                "lat":f"{lat}",
                "lon":f"{lon}"
            })
            if place:
                print("FOUND DB")
                id = str(place["_id"])
                cache.set(key, id, timeout=86400)
            else:
                print("NOT FOUND DB")
                response = NominatimReverse.get_response(lat, lon)
                print(response)
                if response:
                    response["coordinates"] = [float(response["lat"]),float(response["lon"])]
                    result = resqPlaces.create(response)
                    print(result.inserted_id)
                    place = resqPlaces.find_one({"_id" : result.inserted_id})
                    id = str(result.inserted_id)
                    cache.set(key, id, timeout=86400)
                    
    emergencies = resqEmergency.get_emergency_type(data)
    if emergencies:
        print("Emergency Found")
        
        
    info = {
    "user": user,
    "emergency_type": emergencies.get("emergency_types", []),
    "total_danger": emergencies.get("danger_level", 0),
    "tags": emergencies.get("tags", [])
    }
    
    serializer = AlertSerializer(data=info)
    if serializer.is_valid():
        serializer.validated_data["location"] = {
        "_id": ObjectId(id),
        'coordinates': place["coordinates"],
        'display_name': place["display_name"]
    }
        serializer.save() 
        layer = get_channel_layer()
        async_to_sync(layer.group_send)(
                "emergency_alerts" ,
                {"type" : "get_alerts",
                 "data" :"New Alert!"})
        return serializer.data
    else:
        return serializer.errors
            
@shared_task
def usgs_alerts():
    fetcher = SyriaEarthquakeFetcher(days_back=3, min_magnitude=4)
    earthquakes = fetcher.fetch()
    if earthquakes :      
        status = FireBase.send_notification_all_users(
            topic="alert",
            title="⚠️ Earthquake Alert ",
            body="We just detected shaking near your area. Confirm Your Status NOW")
        if status :
                return earthquakes
       
@shared_task
def get_alerts_background_task(user_id, coordinates):
    skills = profiles.get_skills(user_id)

    print(skills)
    alerts= resqAlerts.get_nearby_alerts(coordinates = coordinates,skills=skills)
    
    serializer = LocationSerializer(alerts, many=True)
    
    layer = get_channel_layer()    
    async_to_sync(layer.group_send)("emergency_alerts",{
        "type" : "send_locations_to_ws",
        "locations" : serializer.data})
    return serializer.data

