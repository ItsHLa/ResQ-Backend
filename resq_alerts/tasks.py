import json
import logging

from utils.firebase import FireBase
from utils.graph_hopper_helper import GraphHopperHelper
# from utils.firebase import FireBase
from utils.usgs_helper import SyriaEarthquakeFetcher
from profiles.models import profiles
logger = logging.getLogger("celery")
from django_celery_beat.models import PeriodicTask, IntervalSchedule
from celery import shared_task
from django.core.cache import cache
from resq_alerts.models import AlertManager
from resq_alerts.serializers import LocationSeriaizer,GetLocationSeriaizer
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync 

@shared_task
def reverse_geocode_task(data):
    lat = data["lat"]
    lon = data["lon"]
    key = f"location:{round(lat, 4)}:{round(lon, 4)}"
    info = cache.get(key)
    
    if not info:
        info = GraphHopperHelper.reverse_geocode_graphhopper(lat=lat, lon=lon)
        cache.set(key, info, timeout=86400)
        
    data["location"] = info    
    serializer = LocationSeriaizer(data=data)
    if serializer.is_valid():
        serializer.save()
    layer = get_channel_layer()
    async_to_sync(layer.group_send)(
                "emergency_alerts" ,
                {"type" : "get_alerts",
                 "data" :"New Alert!"})
    return info
               
    
@shared_task
def usgs_alerts():
    fetcher = SyriaEarthquakeFetcher(days_back=3, min_magnitude=4)
    earthquakes = fetcher.fetch()
    if earthquakes :
        status = FireBase.send_notification_all_users(
            title="⚠️ Earthquake Alert ",
            body="We just detected shaking near your area. Confirm Your Status NOW")
        if status :
                return earthquakes
    
    
@shared_task
def get_alerts_background_task(user_id, coordinates):
    profile = profiles.find_one(
        query = {"user_id" : user_id}
    )
    print("coordinates",str(coordinates))
    user_skill_types = [skill["type"] for skill in profile["skills"]]
    print(user_skill_types)
    alerts = AlertManager.get_alerts(
        tags=user_skill_types,
        user=coordinates
        
    )
    serializer = GetLocationSeriaizer(alerts, many=True)
    
    layer = get_channel_layer()    
    async_to_sync(layer.group_send)("emergency_alerts",{
        "type" : "send_locations_to_ws",
        "locations" : serializer.data})
    return serializer.data