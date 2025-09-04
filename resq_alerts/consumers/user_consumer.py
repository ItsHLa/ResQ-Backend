import json
from channels.generic.websocket import AsyncWebsocketConsumer
from resq_alerts.serializers.location_serializers import AlertLocationSerializer
from resq_alerts.tasks import create_report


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
        
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            "user_alerts",
            self.channel_name
        )
    
    async def receive(self, text_data=None, bytes_data=None):
        data = json.loads(text_data)
        
        serializer = AlertLocationSerializer(data=data)
        if serializer.is_valid():
            print(serializer.validated_data)
            
            if data["anonymous"] and "Anonymous" not in str(self.user):
                self.user = f"Anonymous{self.user}"
        
            create_report.delay(
                data=serializer.validated_data,
                user=self.user)
            
        else:
            await self.send(text_data=json.dumps({"error" : f"{serializer.errors}"}))

    async def send_status(self, event):
        await self.send(text_data=json.dumps({"data" : event["data"]}))
