from rest_framework.response import Response
from profiles.serializers.profile_serializer import ProfilePhotoSerializer, ProfileSerializer
from utils.status import Status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from profiles.models import profiles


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
