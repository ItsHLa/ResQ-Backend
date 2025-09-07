from bson import ObjectId
from ResQ import settings
from resq_alerts.serializers.alert_serializers import AlertSerializer
from resq_alerts.serializers.reporter_serializers import ReporterSerializer
from resq_maps.models import resqPlaces
from datetime import datetime
from celery import shared_task
from django.core.cache import cache
from resq_alerts.models.resq_report_model import resqReports
from resq_alerts.models.emergency_type_models import resqEmergency
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from utils.usgs_helper import SyriaEarthquakeFetcher 

@shared_task
def create_report(data, user):
    lat=data.pop("lat")
    lon=data.pop("lon")
    
    print(f"lat {lat}")
    print(f"lon {lon}")
    
    key = f"{lat}_{lon}"
    cache_key = cache.get(key)
    place = None
    id = None
    trusted = True
    
    if cache_key:
        print("place found cache")
        id = cache_key
        place = resqPlaces.find_one({"_id" : ObjectId(cache_key)})
    else:
        place = resqPlaces.find_in_db(lat,lon)
        
        if(place):
            print("FOUND DB")
        if not place:
            print("NOT FOUND DB")
            place = resqPlaces.get_from_api(lat,lon)
                
    id = str(place["_id"])
    cache.set(key, id, timeout=86400)          
    emergency = resqEmergency.get_emergency_type(data)
    
    if settings.SIMULATE_QUAKE :
        quakes = SyriaEarthquakeFetcher.fetch()
    else:
        quakes = SyriaEarthquakeFetcher.get_news(filter_syria=True)
    layer = get_channel_layer()
    if quakes:
    
        count = resqReports.get_reporters_count(
            user_to_exclude= user,
           id= place["_id"])
        if count == 0 :
                trusted = False
        else : 
                resqReports.update_all({"trusted" : False},{"$set":{"trusted" : True}})
    
        alert = {
            "emergency_type": data["emergency_type"],
            "tags": emergency.get("tags", [])}
    
        report = {
        "user": user,
        "report_danger_level": emergency.get("total_danger", 0),
        "emergency_type": data["emergency_type"],
        "location_id" : id,
        "trusted" : trusted
        }
        # layer = get_channel_layer()

        infoSerializer = ReporterSerializer(data=report)
        if infoSerializer.is_valid():
            infoSerializer.save()
            print("INFO SAVED")
        else:
            async_to_sync(layer.group_send)(
                    "user_alerts" ,
                    {"type" : "send_status",
                    "data" :infoSerializer.errors})
            return infoSerializer.errors
            
            
        if trusted : 
            alertSerializer = AlertSerializer(data=alert)
            if alertSerializer.is_valid():
                alertSerializer.validated_data["location"] = {
                            "_id": ObjectId(id),
                            'coordinates': place["coordinates"],
                            'display_name': place["display_name"],}
                alertSerializer.save() 
                
                async_to_sync(layer.group_send)(
                    "emergency_alerts" ,
                    {"type" : "get_alerts",
                    "data" :"New Alert!"})
                async_to_sync(layer.group_send)(
                    "user_alerts" ,
                    {"type" : "send_status",
                    "data" :"SOS Sent!"})
                return  "SOS Sent!"
            else:
                async_to_sync(layer.group_send)(
                    "user_alerts" ,
                    {"type" : "send_status",
                    "data" :alertSerializer.errors})
                return  alertSerializer.errors
        else:
            async_to_sync(layer.group_send)(
                    "user_alerts" ,
                    {"type" : "send_status",
                    "data" :"Report Saved Waiting To Be Verified!"})
            return "Report Saved Waiting To Be Verified!"
    else:
        # layer = get_channel_layer()
        async_to_sync(layer.group_send)(
                    "user_alerts" ,
                    {"type" : "send_status",
                    "data" :"There is NO Quakes in Your Area!"})
        return "There is NO Quakes in Your Area!"