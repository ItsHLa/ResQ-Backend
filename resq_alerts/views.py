from bson import ObjectId
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from resq_alerts.models.emergency_type_models import resqEmergency
from resq_alerts.models.resq_report_model import resqReports
from resq_alerts.serializers.reporter_serializers import GetReporterSerializer
from resq_alerts.serializers.emergency_type_serializer import EmergencyTypeSerializer
from utils.status import Status
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .serializers import  TeamStatusSerializer
# Create your views here.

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
