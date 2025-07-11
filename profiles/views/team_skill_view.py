from rest_framework.response import Response
from authenticate.utils.permissions import IsEmergencyUser
from profiles.serializers.emergency_serializer import EmergencyInfoSerializer, GetTeamSkillsSerializer
from utils.status import Status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from ..models import profiles,resqTeams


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
  
  