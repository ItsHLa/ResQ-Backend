from profiles.serializers.profile_serializer import ProfileSerializer
from profiles.serializers.safty_serializer import SaftySerializer, UserStatusSerializer
from utils.status import Status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from profiles.models import profiles
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync


class MySafetyView(APIView):
    permission_classes=[IsAuthenticated]
    
    def put(self, request):
        data = request.data
        user = request.user
        serializers = SaftySerializer(data=data)
        if serializers.is_valid():
            serializers.add_to_my_safty(
                user=user.id,
                validated_data=serializers.validated_data)
            return Response({"msg" : "Added Successfuly!"}, status=Status.OK)
        else:
            return Response(serializers.errors,status=Status.BAD_REQUEST)
        
    def delete(self, request):
        data = request.data
        user = request.user
        serializers = SaftySerializer(data=data)
        if serializers.is_valid():
            serializers.remove_from_my_safty(
                user=user.id,
                validated_data=serializers.validated_data)
            return Response({"msg" : "Removed Successfuly!"}, status=Status.OK)
        else:
            return Response(serializers.errors,status=Status.BAD_REQUEST)
    
    def get(self, request):
        user = request.user
        close_ids = profiles.find_one(
            query={"user_id" : user.id},
            projection={"my_safty" : 1}
        )["my_safty"]
        
        close = profiles.find({
            "user_id" : {"$in" : close_ids},},
            {
                "user_id" : 1, 
                "photo_url" : 1,
                "status": 1,
                "location" : 1
            }
        )
               
        serializer = SaftySerializer(close,many=True)
        return Response(serializer.data,status=Status.OK)
     
class MarkSafeView(APIView):
    permission_classes=[IsAuthenticated]
    
    def put(self, request):
        data = request.data
        user = request.user
        serializers = SaftySerializer(data=data)
        if serializers.is_valid():
            serializers.mark_status(
                user=user.id,
                validated_data=serializers.validated_data
            )
            layer = get_channel_layer()
            async_to_sync(layer.group_send)(
                    "emergency_alerts" ,
                    {"type" : "get_alerts",
                    "data" :"New Alert!"})
            return Response({"status" : "success"}, status=Status.OK)
        else:
            return Response(serializers.errors,status=Status.BAD_REQUEST)
        
    def get(self, request):
        id = request.user.id
        user_profile = profiles.find_one({"user_id" : id},{"_id":0, "user_id":1, "status":1,"location" : 1 })
        serializer = SaftySerializer(user_profile)
        return Response(serializer.data, status=Status.OK)
    