import json
from channels.generic.websocket import WebsocketConsumer
from asgiref.sync import async_to_sync

from .models import AlertManager
from .serializers import GetLocationSeriaizer, LocationSeriaizer

class UserAlert(WebsocketConsumer):
    def connect(self):
        user = self.scope["user"]
        
        if not user.is_authenticated:
            self.close(code=403)
            return
        
        self.user = user.id
        
        async_to_sync(
            self.channel_layer.group_add
        )(
            "user_alerts",
            self.channel_name
        )
        self.accept()
        
    def disconnect(self, code):
        async_to_sync(
            self.channel_layer.group_discard
        )(
            "user_alerts",
            self.channel_name
        )
    
    def receive(self, text_data=None, bytes_data=None):
        data = json.loads(text_data)
        
        serializer = LocationSeriaizer(data=data)
        if serializer.is_valid():
            serializer.validated_data["user_id"] = self.user
            serializer.save()
            async_to_sync(self.channel_layer.group_send)(
                "emergency_alerts" ,{
                "type" : "alert_handler"
            } 
            )
        else:
            self.send(text_data=json.dumps(
                {
                    "error" : f"{serializer.errors}"
                }
            ))
        

class EmergencyAlert(WebsocketConsumer):
    def connect(self):
        user = self.scope["user"]
        
        if not user.is_authenticated:
            self.close(code=403)
            return
        
        self.user = user.id
        
        async_to_sync(
            self.channel_layer.group_add
        )(
            "emergency_alerts",
            self.channel_name
        )
        self.accept()
        
    def disconnect(self, code):
        async_to_sync(
            self.channel_layer.group_discard
        )(
            "emergency_alerts",
            self.channel_name
        )
    def alert_handler(self, event):
        query = AlertManager.get_all_locations()
        locations = GetLocationSeriaizer(query, many = True).data
        
        if "update" in event.keys():
            self.send(
            text_data=json.dumps({
                "update" : event["update"],
                "locations" : locations}))
        else:
            self.send(
            text_data=json.dumps({
                    "locations" : locations}))