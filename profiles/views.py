from rest_framework.response import Response
from utils.status import Status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import profiles
from .serializer import *
# Create your views here.

class ProfileDetailsView(APIView):
    permission_classe = [IsAuthenticated]
    
    def put(self, request, *args, **kwargs):
        data = request.data
        profile = profiles.find({"user_id":request.user.id})
        serializer = ProfileSerializer(instance = profile, data=data)
        if serializer.is_valid():
            profile = serializer.save()
            serializer = ProfileSerializer(profile)
            return Response(serializer.data,status=Status.OK)
        return Response(serializer.errors,status=Status.BAD_REQUEST)
        
    def get(self, request, *args, **kwargs):
        user = request.user
        profile = profiles.find({"user_id":request.user.id})
        serializer = ProfileSerializer(instance= profile)
        return Response(serializer.data,status=Status.OK)
    
    def delete(self, request, *args, **kwargs):
        user = request.user
        profiles.delete({"user_id":user.id})
        user.delete()
        return Response(status=Status.OK)