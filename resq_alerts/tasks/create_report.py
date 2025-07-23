from bson import ObjectId
from resq_alerts.serializers.alert_serializers import AlertSerializer
from resq_alerts.serializers.reporter_serializers import ReporterSerializer
from utils.open_street_api import NominatimReverse
from resq_maps.models import resqPlaces
from datetime import datetime

from celery import shared_task
from django.core.cache import cache

from resq_alerts.models.emergency_type_models import resqEmergency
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
                    
    emergency = resqEmergency.get_emergency_type(data)
    print(list(emergency))
    alert = {
        "emergency_type": data["emergency_type"],
        "tags": emergency.get("tags", [])
    }
    report = {
    "user": user,
    "report_danger_level": emergency.get("total_danger", 0),
    "emergency_type": data["emergency_type"],
    "sent_at" : datetime.now()
    }
    print(report)
    infoSerializer = ReporterSerializer(data=report)
    if infoSerializer.is_valid():
        infoSerializer.validated_data["location_id"]= ObjectId(id),
        infoSerializer.save()
        print("INFO SAVED")
        
    
    alertSerializer = AlertSerializer(data=alert)
    if alertSerializer.is_valid():
        alertSerializer.validated_data["location"] = {
        "_id": ObjectId(id),
        'coordinates': place["coordinates"],
        'display_name': place["display_name"]
    }
        alertSerializer.save() 
        layer = get_channel_layer()
        async_to_sync(layer.group_send)(
                "emergency_alerts" ,
                {"type" : "get_alerts",
                 "data" :"New Alert!"})
        return alertSerializer.data
    else:
        return alertSerializer.errors
      