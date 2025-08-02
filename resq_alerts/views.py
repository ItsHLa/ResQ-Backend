from bson import ObjectId
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response

from resq_alerts.serializers.location_serializers import LocationTrackingSerializer

from resq_alerts.models.emergency_type_models import resqEmergency
from resq_alerts.models.resq_report_model import resqReports
from resq_alerts.serializers.reporter_serializers import GetReporterSerializer
from resq_alerts.serializers.emergency_type_serializer import EmergencyTypeSerializer
from utils.status import Status
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .serializers import  TeamStatusSerializer


class EmergencyTypes(APIView):
    
    def get(self, request):
        types = resqEmergency.find({},{"description" : 1 , "emergency_type" : 1})
        serializer = EmergencyTypeSerializer(types, many=True)
        return Response(serializer.data,status=Status.OK)


class AlertDetailsView(APIView):
    permission_classes=[IsAuthenticated]
    
    def post(self, request):
        data = request.data
        serializer = TeamStatusSerializer(data=data, many=False)
        if serializer.is_valid():
            serializer.validated_data['user'] =request.user.id 
            serializer.set_status(data = serializer.validated_data)
            layer = get_channel_layer()
            async_to_sync(layer.group_send)(
                "emergency_alerts",
                {
                    "type" : "get_alerts",
                    "data" : "Team Status Update"
                }
            )
            return Response({"status" : "success"},status=Status.OK)
        else:
            return Response(serializer.errors,status=Status.BAD_REQUEST)
        
    def get(self,request):
        id = request.query_params.get('id')
        info = resqReports.find_one({"location_id" : ObjectId(id)})
        serializer = GetReporterSerializer(info,many=False)
        return Response(serializer.data,status=Status.OK)


class LocationTrackingView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, *args, **kwargs):
        pass

    def post(self, request, *args, **kwargs):
        data = request.data
        user_id = request.user.id
        serializer = LocationTrackingSerializer(data=data)
        if serializer.is_valid():
            serializer.validated_data["user_id"] = user_id
            serializer.save()
            return Response({"msg":"Success"},status=Status.OK)
        else:
            return Response({"msg":"Failed"},status=Status.BAD_REQUEST)
        