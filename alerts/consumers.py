import json
from channels.generic.websocket import AsyncWebsocketConsumer,WebsocketConsumer
from asgiref.sync import async_to_sync,sync_to_async
from celery.result import AsyncResult

from alerts.tasks import get_locations, reverse_geocode_task
from utils.graph_hopper_helper import GraphHopperHelper

from .models import AlertManager
from .serializers import GetLocationSeriaizer, LocationSeriaizer

class UserAlert(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]
        
        if not user.is_authenticated:
            await self.close(code=403)
            return
        
        self.user = user.id
        
        
        await self.channel_layer.group_add(
            "user_alerts",
            self.channel_name
        )
        await self.accept()
        
    async def disconnect(self, code):
        await self.channel_layer.group_discard(
            "user_alerts",
            self.channel_name
        )
    
    async def receive(self, text_data=None, bytes_data=None):
        data = json.loads(text_data)
        
        serializer = LocationSeriaizer(data=data)
        if serializer.is_valid():
            serializer.validated_data["user_id"] = self.user
        
            task = await sync_to_async(reverse_geocode_task.delay)(
                serializer.validated_data
            )

        else:
            await self.send(text_data=json.dumps(
                {
                    "error" : f"{serializer.errors}"
                }
            ))
            
            
            
class EmergencyAlert(AsyncWebsocketConsumer):
    
    async def connect(self):
        user = self.scope["user"]
        
        if not user.is_authenticated:
           await  self.close(code=403)
           return
        
        self.user = user.id
        
        
        await  self.channel_layer.group_add(
            "emergency_alerts",
            self.channel_name
        )
        await self.accept()
        
    async def disconnect(self, code):
        
        await  self.channel_layer.group_discard(
            "emergency_alerts",
            self.channel_name
        )
        
    async def alert_handler(self, event):
        await sync_to_async(get_locations.delay)()
    
    async def send_locations_to_ws(self, event):
        await self.send(text_data=json.dumps({
        "locations": event["locations"],
        "status": "Locations Fetched"
    })) 
      
    async def receive(self, text_data=None, bytes_data=None):
        data = json.loads(text_data)
        if data["type"] == "get_locations":
            await self.alert_handler({"type": "alert_handler"})