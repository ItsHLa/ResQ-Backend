       
from celery import shared_task
from profiles.models import profiles
from resq_alerts.models.alert_model import resqAlerts
from resq_alerts.serializers.location_serializers import LocationSerializer
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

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

