from django.urls import path
from resq_alerts.consumers import UserAlert,EmergencyAlert
a_routing = [
    path("ws/alerts/location/",UserAlert.as_asgi()),
    path("ws/alerts/emergency/",EmergencyAlert.as_asgi())
]