from bson import ObjectId
from rest_framework.views import APIView
from rest_framework.response import Response
from resq_alerts.models import resqEmergency
from utils.status import Status
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .serializers import TeamStatusSerializer
# Create your views here.

class EmergencyTypes(APIView):
    
    def get(self, request):
        types = resqEmergency.collection.distinct("emergency_type")
        return Response({"types" : types},status=Status.OK)

class TeamStatusView(APIView):
    
    def post(self, request, alert):
        data = request.data
        data["id"] = alert
        serializer = TeamStatusSerializer(data=data, many=False)
        if serializer.is_valid():
            serializer.update_status(data = serializer.validated_data)
            layer = get_channel_layer()
            async_to_sync(layer.group_send)(
                "emergency_alerts",
                {
                    "type" : "alert_handler",
                    "update" : "Team Status Update"
                }
            )
            return Response(status=Status.OK)
        else:
            return Response(serializer.errors,status=Status.BAD_REQUEST)