import json
from urllib.parse import parse_qs
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async
from resq_alerts.tasks import create_report, get_alerts_background_task
from .serializers import  GetAlertLocationSerializer
from django.core.cache import cache


class UserAlert(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]
        # query_string = self.scope["query_string"].decode()
        # params = parse_qs(query_string)
        # anonymous = params.get("anonymous",0)
        
        if not user.is_authenticated:
            await self.close(code=403)
            return
        
        self.user = user.id
        
        # if anonymous:
        #     self.user = f"Anonymous{user.id}"
        # else:
        #     self.user = user.id
        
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
        
        serializer = GetAlertLocationSerializer(data=data)
        if serializer.is_valid():
            print(serializer.validated_data)
            
            if data["anonymous"]:
                self.user = f"Anonymous{self.user.id}"
        
            create_report.delay(
                data=serializer.validated_data,
                user=self.user)

        else:
            await self.send(text_data=json.dumps({"error" : f"{serializer.errors}"}))




class EmergencyAlert(AsyncWebsocketConsumer):
    
    async def get_location(self, data):
            if all(key in data for key in ["lat", "lon"]):
                self.coordinate = {
                    "lat": float(data["lat"]),
                    "lon": float(data["lon"])
                }
                await sync_to_async(cache.set)(
                    f'user_{self.user}_location',
                    self.coordinate,
                    timeout=86400
                )
            else:
                self.coordinate = await sync_to_async(cache.get)(f'user_{self.user}_location')
                
            if not self.coordinate:
                await self.send(json.dumps({
                "error": "Location Not Found"}))
                return False
            return True
         
    async def connect(self):
        user = self.scope["user"]
        
        is_auth = await sync_to_async(lambda: user.is_authenticated)()
        is_emergency = await sync_to_async(user.has_role)("emergency")
        
        if (not is_auth) or (not is_emergency):
            await self.close(code=403)
            return
        
        self.user = user.id
        
        await self.channel_layer.group_add(
            "emergency_alerts",
            self.channel_name
        )
        await self.accept()
    
    async def disconnect(self, code):
        await self.channel_layer.group_discard(
            "emergency_alerts",
            self.channel_name
        )
    
    async def get_alerts(self, event):
        success = await self.get_location(event["data"])
        if hasattr(self, 'coordinate') and success:
            get_alerts_background_task.delay(self.user, self.coordinate)
        else:
           await self.send(text_data=json.dump({"data" : "error"}))
    
    async def send_locations_to_ws(self, event):
        await self.send(text_data=json.dumps({
            "locations": event["locations"],
            "status": "Location Fetched"
        }))
        
    async def send_notification(self, event):
        await self.send(
            text_data=json.dumps(event)
        )
    
    
    async def receive(self, text_data=None, bytes_data=None):
        try:
            data = json.loads(text_data)
            if data.get("type") == "get_alerts":
                success = await self.get_location(data)
                if success and hasattr(self, 'coordinate'):
                    self.coordinate = [self.coordinate["lat"], self.coordinate["lon"]]
                    get_alerts_background_task.delay(self.user, self.coordinate)
            if data.get("type") == "notification":
                await self.send_notification(data["data"])
                
                
                    
        except json.JSONDecodeError:
            await self.send(json.dumps({
                "error": "JSON Format Incorrect"
            }))
        except Exception as e:
            await self.send(json.dumps({
                "error": "Server Error",
                "details": str(e)
            }))
            
