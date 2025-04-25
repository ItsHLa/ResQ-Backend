import logging

from maps.graph_hopper_helper import GraphHopperHelper

logger = logging.getLogger("celery")

from celery import shared_task
from django.core.cache import cache
from resq_alerts.models import AlertManager
from resq_alerts.serializers import LocationSeriaizer,GetLocationSeriaizer
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync 
@shared_task
def reverse_geocode_task(data):
    lat = float(data["lat"])
    lon = float(data["lon"])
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
                "emergency_alerts" ,{
                "type" : "alert_handler"
            } 
            )
    return info
        
        
@shared_task
def get_locations():
    query = AlertManager().get_all_locations()
    locations = GetLocationSeriaizer(query, many=True).data
    layer = get_channel_layer()    
    async_to_sync(layer.group_send)("emergency_alerts",{
        "type" : "send_locations_to_ws",
        "locations" : locations})
    return locations
    