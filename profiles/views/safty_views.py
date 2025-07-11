from profiles.serializers.profile_serializer import ProfileSerializer
from utils.status import Status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from profiles.models import profiles



class MySafetyView(APIView):
    permission_classes=[IsAuthenticated]
    
    def put(self, request):
        data = request.data
        user = request.user
        serializers = ProfileSerializer(data=data)
        if serializers.is_valid():
            instance = serializers.add_my_safty(
                user=user.id,
                validated_data=serializers.validated_data
            )
            serializer = ProfileSerializer(instance, many = False)
        return Response(serializer.data, status=Status.OK)
    
    def get(self, request):
        user = request.user
        close_ids = profiles.find_one(
            query={"user_id" : user.id},
            projection={"my_safty" : 1}
        )["my_safty"]
        print(close_ids)
        
        close = profiles.find({
            "user_id" : {"$in" : close_ids},
            "is_marked_safe" : True
        })
               
        serializer = ProfileSerializer(close,many=True)
      
        return Response(serializer.data,status=Status.OK)
     

class MarkSafeView(APIView):
    permission_classes=[IsAuthenticated]
    
    def put(self, request):
        data = request.data
        user = request.user
        serializers = ProfileSerializer(data=data)
        if serializers.is_valid():
            instance = serializers.mark_safe(
                user=user.id,
                validated_data=serializers.validated_data
            )
        return Response({"status" : "success"}, status=Status.OK)
    