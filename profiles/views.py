from rest_framework.response import Response
from authenticate.utils.permissions import IsEmergencyUser
from utils.status import Status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import profiles
from .serializer import *

class ProfileDetailsView(APIView):
    permission_classes = [IsAuthenticated]
    
    def put(self, request, *args, **kwargs):
        data = request.data
        profile = profiles.find_one({"user_id": request.user.id})
        
        if not profile:  
            return Response({"error": "Profile not found"}, status=Status.NOT_FOUND)
        
        serializer = ProfileSerializer(instance=profile, data=data)
        if serializer.is_valid():
            profile = serializer.save()
            return Response(serializer.data, status=Status.OK)
        return Response(serializer.errors, status=Status.BAD_REQUEST)
        
    def get(self, request, *args, **kwargs):
        profile = profiles.find_one({"user_id": request.user.id})
        
        if not profile:
            return Response({"error": "Profile not found"}, status=Status.NOT_FOUND)
        
        serializer = ProfileSerializer(profile)
        return Response(serializer.data, status=Status.OK)
    
    def delete(self, request, *args, **kwargs):
        user = request.user
        profile = profiles.find_one({"user_id": user.id})
        
        if not profile:
            return Response({"error": "Profile not found"}, status=Status.NOT_FOUND)
        
        if profile:
            profiles.delete({"user_id": user.id})  # Ensure profile exists before deletion
        
        user.delete()
        return Response({"message": "Account deleted successfully"}, status=Status.OK)

class ProfilePhotoView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, *args, **kwargs):
        profile = profiles.find_one({"user_id": request.user.id})

        if not profile:
            return Response({"error": "Profile not found"}, status=Status.NOT_FOUND)

        serializer = ProfilePhotoSerializer(profile)
        return Response(serializer.data, status=Status.OK)

    def post(self, request, *args, **kwargs):
        profile = profiles.find_one({"user_id": request.user.id})
        
        if not profile:
            return Response({"error": "Profile not found"}, status=Status.NOT_FOUND)

        serializer = ProfilePhotoSerializer(instance=profile, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Profile photo updated successfully"}, status=Status.OK)
        
        return Response(serializer.errors, status=Status.BAD_REQUEST)

class DeactivateAccountView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, *args, **kwargs):
        request.user.is_active = False
        request.user.save()
        return Response({"message": "Account deactivated successfully"}, status=Status.OK)

class UserInfoView(APIView):
    permission_classes = [IsAuthenticated]
    
    def put(self, request, *args, **kwargs):
        user = request.user
        serializer = UserInfoSerializer(instance=user, data=request.data)
        if serializer.is_valid():
            instance = serializer.save()
            return Response(serializer.data, status=Status.OK)

        return Response(serializer.errors, status=Status.BAD_REQUEST)


class EmergencyInfoView(APIView):
    permission_classes = [IsAuthenticated , IsEmergencyUser]
    def put(self, request, *args, **kwargs):
      data = request.data  
      user = request.user
      profile = profiles.find_one(query={"user_id" : user.id})
      if not profile:
            return Response({"error": "Profile not found"}, status=Status.NOT_FOUND)
      serializer = EmergencyInfoSerializer(instance= profile,data =data)
      if serializer.is_valid():
          serializer.save()
          return Response(status=Status.OK)
      return Response(serializer.errors,status=Status.BAD_REQUEST)