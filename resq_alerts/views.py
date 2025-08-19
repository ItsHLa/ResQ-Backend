from bson import ObjectId
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from profiles.serializers.profile_serializer import ProfileSerializer
from profiles.serializers.safty_serializer import SaftySerializer
from resq_alerts.models.alert_model import resqAlerts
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
    
class UserReportsView(APIView):
    permission_classes=[IsAuthenticated]
    
    def get(self, request):
        user =request.user
        print(id)
        info = resqReports.find(
            {
                "$or" : [
                {"user" : {'$regex' : str(user.id)}},
                {"user" : user.id}]
            }
        )
        
        serializer = GetReporterSerializer(info,many=True)
            
        return Response(serializer.data,status=Status.OK)
    
    def delete(self, request):
        data = request.data
        serializer = GetReporterSerializer(data=data)
        if(serializer.is_valid()):
            report_id = serializer.validated_data["id"]
            print(report_id)
            resqReports.delete({'_id' : report_id})
            
            return Response({"msg":"Success"},status=Status.OK)
        else:
            return Response({"error" : serializer.errors},status=Status.BAD_REQUEST)
            
class LocationTrackingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        data = request.data
        user_id = request.user.id
        serializer = LocationTrackingSerializer(data=data)
        if serializer.is_valid():
            serializer.validated_data["user_id"] = user_id
            serializer.save()
            return Response({"msg":"Success"},status=Status.OK)
        else:
            return Response({"error":"Failed"},status=Status.BAD_REQUEST)

class DamagedUsersView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        data = request.data
        seriaizer = SaftySerializer(data = data)
        if seriaizer.is_valid():
            seriaizer.mark_status(
                user=seriaizer.validated_data["user_id"],
                validated_data={"status" : "Rescued"})
            return Response({"status" : "Success"},status=Status.OK)
        return Response(seriaizer.errors,status=Status.BAD_REQUEST)         
            
    def get(self,request):
        search_query = request.GET.get("q",None)
        if not search_query:
            return Response({"error" : "Search query Cant be empty"}, status=Status.OK)
        users = resqAlerts.get_damaged_users(
            id=ObjectId(search_query))
        serializer = SaftySerializer(users, many=True)
        return Response(serializer.data,status=Status.OK)

