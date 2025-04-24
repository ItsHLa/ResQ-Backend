from bson import ObjectId
from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from resq_alerts.models import AlertManager
from utils.status import Status
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .serializers import TeamStatusSerializer
# Create your views here.

class TeamStatusView(APIView):
    
    def post(self, request, alert):
        data = request.data
        serializer = TeamStatusSerializer(data=data, many=False)
        if serializer.is_valid():
            AlertManager.update_team_status(
                data=serializer.validated_data,
                alert=ObjectId(alert))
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