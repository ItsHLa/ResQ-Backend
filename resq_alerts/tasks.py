import json
import logging
from bson import ObjectId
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

@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def reverse_geocode_task(self, data, user):
    print(data)
    try:
        key = f"{data["lat"]}_{data["lon"]}"
        cache_key = cache.get(key)
        place = None
        location = {
            "lat": data.pop("lat"),
            "lon": data.pop("lon"),
        }
        
        if cache_key:
            place = resqPlaces.find_one({"_id": ObjectId(cache_key)})
        else:
            place = resqPlaces.find_one(location)
            if place:
                logger.info("Place found in database")
                cache.set(key, str(place["_id"]), timeout=86400)
            else:
                logger.info("Place not found, fetching from API")
                response = NominatimReverse.get_response(33.5138, 36.2765)
                if response:
                    id = resqPlaces.create(response)
                    cache.set(key, str(id), timeout=86400)
                    place = resqPlaces.find_one({"_id": id})

        if not place:
            raise ValueError("Failed to get or create place data")

        emergency = resqEmergency.find_one(
            query={"emergency_type": data["emergency_type"]})
        
        if not emergency:
            raise ValueError("Emergency type not found")

        info = {
            "user": user,
            "emergency_type": emergency["emergency_type"],
            "danger_level": emergency["emergency_code"],
            "tags": emergency["response_teams"],
            "location": {
                "id": str(place["_id"]),
                "coordinates": place["location"]["coordinates"],
                "display_name": place["display_name"]
            } 
        }

        serializer = LocationSerializer(data=info)
        if serializer.is_valid():
            serializer.save()
            layer = get_channel_layer()
            async_to_sync(layer.group_send)(
                "emergency_alerts",
                {
                    "type": "get_alerts",
                    "data": "New Alert!"
                })
            return serializer.data
        else:
            logger.error(f"Serializer errors: {serializer.errors}")
            raise ValueError(f"Invalid data: {serializer.errors}")

    except Exception as e:
        logger.error(f"Error in reverse_geocode_task: {str(e)}")
        raise self.retry(exc=e)

@shared_task(bind=True, max_retries=3, default_retry_delay=120)
def usgs_alerts(self):
    try:
        fetcher = SyriaEarthquakeFetcher(days_back=3, min_magnitude=4)
        earthquakes = fetcher.fetch()
        
        if earthquakes:
            status = FireBase.send_notification_all_users(
                topic="alert",
                title="⚠️ Earthquake Alert",
                body="We just detected shaking near your area. Confirm Your Status NOW")
            
            if not status:
                logger.error("Failed to send Firebase notifications")
                raise Exception("Firebase notification failed")
            
            return earthquakes
        else:
            logger.info("No earthquakes detected")
            return None

    except Exception as e:
        logger.error(f"Error in usgs_alerts: {str(e)}")
        raise self.retry(exc=e)

@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def get_alerts_background_task(self, user_id, coordinates):
    try:
        profile = profiles.find_one(
            query={"user_id": user_id},
            projection={"skills": 1})
        
        if not profile:
            raise ValueError("User profile not found")

        skills = [skill["type"] for skill in profile["skills"]]
        alerts = resqAlerts.get_alerts(coordinates=coordinates, skills=skills)
        
        serializer = GetLocationSeriaizer(alerts, many=True)
        
        layer = get_channel_layer()    
        async_to_sync(layer.group_send)(
            "emergency_alerts",
            {
                "type": "send_locations_to_ws",
                "locations": serializer.data
            })
        
        return serializer.data

    except Exception as e:
        logger.error(f"Error in get_alerts_background_task: {str(e)}")
        raise self.retry(exc=e)