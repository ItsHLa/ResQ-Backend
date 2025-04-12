from django.urls import path
from .consumers import UserAlert
a_routing = [
    path("ws/alerts/location/",UserAlert.as_asgi())
]