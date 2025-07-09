from rest_framework.response import Response
from authenticate.utils.permissions import IsEmergencyUser
from utils.status import Status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import profiles,resqTeams
from .serializer import *
from django.db.models import Q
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
    
    def get(self, request): 
        search_query = request.GET.get("q","")
        users = User.objects.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
        serializer = UserInfoSerializer(users, many=True)
        return Response(serializer.data, status=Status.OK)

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
    