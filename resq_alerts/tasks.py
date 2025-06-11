import json
import logging
from typing import Dict

from bson import ObjectId
import numpy as np

from utils.firebase import FireBase


from utils.open_street_api import NominatimReverse
from utils.usgs_helper import SyriaEarthquakeFetcher
from profiles.models import profiles
from .models import resqAlerts, resqEmergency
from resq_maps.models import resqPlaces
logger = logging.getLogger("celery")

from celery import shared_task
from django.core.cache import cache

from resq_alerts.serializers import GetLocationSeriaizer, LocationSerializer
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync 

@shared_task
def reverse_geocode_task(data, user):
    key = f"{data["lat"]}_{data["lon"]}"
    cache_key = cache.get(key)
    place = None
    location = {
        "lat" : data.pop("lat"),
        "lon" : data.pop("lon"),
    }
    print(location)
    if cache_key:
        print("place found cache")
        place = resqPlaces.find_one({"_id" : ObjectId(cache_key)})
    else:
            # Try to find existing place
            place = resqPlaces.find_one(query=location)
            if place:
                print("FOUND DB")
                cache.set(key, str(place["_id"]), timeout=86400)
            else:
                print("NOT FOUND DB")
                response = NominatimReverse.get_response(33.5138, 36.2765)
                if response:
                    id = resqPlaces.create(response)
                    cache.set(key, str(id), timeout=86400)
                    
    emergencies = resqEmergency.get_emergency_type(data)
    if emergencies:
        print("Emergency Found")
    
    
    info = {
    "user": user,
    "emergency_type": emergencies.get("emergency_types", []),
    "danger_level": emergencies.get("danger_level", 0),
    "tags": emergencies.get("tags", []),
    "location": {
        "id": str(place["_id"]),
        "coordinates": place["location"]["coordinates"],
        "display_name": place["display_name"]
    }}
    
     
    print(info)
    serializer = LocationSerializer(data=info)
    if serializer.is_valid():
        print(serializer.validated_data)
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
    # profile = profiles.find_one(query = {"user_id" : user_id},projection={"skills" : 1})
    
    # skills = [skill["type"] for skill in profile["skills"]]
    print(skills)
    alerts= resqAlerts.get_nearby_alerts(coordinates = coordinates,skills=skills)
    
    serializer = GetLocationSeriaizer(alerts, many=True)
    
    layer = get_channel_layer()    
    async_to_sync(layer.group_send)("emergency_alerts",{
        "type" : "send_locations_to_ws",
        "locations" : serializer.data})
    return serializer.data

