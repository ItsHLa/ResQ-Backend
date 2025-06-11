from rest_framework.response import Response
from authenticate.utils.permissions import IsEmergencyUser
from utils.status import Status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import profiles,resqTeams
from .serializer import *

class ProfileDetailsView(APIView):
    permission_classes = [IsAuthenticated]
    
    def put(self, request, *args, **kwargs):
        data = request.data
        serializer = ProfileSerializer(data=data)
        if serializer.is_valid():
            profile = serializer.update_profile(
                user= request.user.id,
                validated_data= serializer.validated_data
            )
            serializer = ProfileSerializer(instance=profile)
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
            profiles.delete({"user_id": user.id})  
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
        serializer = ProfilePhotoSerializer( data=request.data)
        if serializer.is_valid():
            serializer.update_photo(
                user= request.user.id,
                validated_data= serializer.validated_data
            )
            return Response({"message": "Profile photo updated successfully"}, status=Status.OK)
        
        return Response(serializer.errors, status=Status.BAD_REQUEST)

class DeactivateAccountView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, *args, **kwargs):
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


class TeamSkillsView(APIView):
    permission_classes = [IsAuthenticated , IsEmergencyUser]
    def get(self, request):
        teams = resqTeams.find({})
        serializer = GetTeamSkillsSerializer(teams,many=True)
        return Response(serializer.data, status=Status.OK)
        
        
    def put(self, request, *args, **kwargs):
      data = request.data  
      user = request.user
      profile = profiles.find_one(query={"user_id" : user.id})
      if not profile:
            return Response({"error": "Profile not found"}, status=Status.NOT_FOUND)
      serializer = EmergencyInfoSerializer(instance= profile,data =data)
      if serializer.is_valid():
          serializer.save()
          return Response({"status":"success"},status=Status.OK)
      return Response(serializer.errors,status=Status.BAD_REQUEST)
  
  
