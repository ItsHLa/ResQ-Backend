from rest_framework.response import Response
from utils.status import Status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import profiles
from .serializer import *

class ProfileDetailsView(APIView):
    permission_classe = [IsAuthenticated]
    
    def put(self, request, *args, **kwargs):
        data = request.data
        profile = profiles.find_one({"user_id":request.user.id})
        serializer = ProfileSerializer(instance = profile, data=data)
        if serializer.is_valid():
            profile = serializer.save()
            serializer = ProfileSerializer(profile, many=False)
            return Response(serializer.data,status=Status.OK)
        return Response(serializer.errors,status=Status.BAD_REQUEST)
        
    def get(self, request, *args, **kwargs):
        profile = profiles.find_one({"user_id":request.user.id})
        serializer = ProfileSerializer(profile, many=False)
        return Response(serializer.data,status=Status.OK)
    
    def delete(self, request, *args, **kwargs):
        user = request.user
        profiles.delete({"user_id":user.id})
        user.delete()
        return Response(status=Status.OK)

class ProfilePhotoView(APIView):
    permission_classe = [IsAuthenticated]
    
    def get(self, request, *args, **kwargs):
        pass

    def post(self, request, *args, **kwargs):
        id = request.user.id
        profile = profiles.find_one({"user_id" : id})
        serializer = ProfilePhotoSerializer(instance=profile, data=request.data)
        if serializer.is_valid() :
            serializer.save()
            return Response(status=Status.OK)
        return Response({"error": "No file provided"},Status.BAD_REQUEST)
    
    
class UserInfoView(APIView):
    permission_classe = [IsAuthenticated]
    
    def put(self, request, *args, **kwargs):
        user = request.user
        data = request.data
        serializer = UserSerializer(instance=user,data=data)
        if serializer.is_valid():
            instance = serializer.save()
            serializer = UserSerializer(instance, many=False)
            return Response(serializer.data,status=Status.OK)
        return Response(serializer.errors,status=Status.BAD_REQUEST)