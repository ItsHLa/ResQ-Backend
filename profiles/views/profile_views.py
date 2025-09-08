from django.conf import settings
from rest_framework.response import Response
from profiles.serializers.profile_serializer import ProfilePhotoSerializer, ProfileSerializer
from utils.img_bb_helper import IMGBBHelper
from utils.status import Status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from profiles.models import profiles
from resq_alerts.models.alert_model import resqAlerts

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
        profiles.update_all(
            filter={"my_safty" :{"$in" :[user.id]}},
            updated_data={
                "$pull":{
                    "my_safty" : {"$in" : [user.id]}
                }
            })
        resqAlerts.update_all(
        filter={"team.user": user.id},
        updated_data={
        "$pull": {
            "team": {"user": {"$in": [user.id]}}
        }
    }
)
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
            url = serializer.post_photo(
                user= request.user.id,
                validated_data= serializer.validated_data
            )
            return Response({"msg": "Profile Photo Updated Successfully",
                             "photo_url" : url}, status=Status.OK)
        
        return Response(serializer.errors, status=Status.BAD_REQUEST)
    
    def delete(self, request, *args, **kwargs):
        id =  request.user.id
        profile = profiles.find_one({"user_id" : id},{"delete_photo_url" : 1})
        print(profile)
        data = IMGBBHelper.delete(profile["delete_photo_url"])
        url = settings.DEFAULT_PROFILE_PHOTO_URL
        if data:
            profile = profiles.update(
                filter = {"user_id" : id},
                updated_data={
                    "$set" : {
                    "photo_url" :url ,
                        "delete_photo_url" : None
                    }})
        
            return Response({"msg": "Profile Photo Deleted Successfully",
                             "photo_url" : url}, status=Status.OK)
        
        return Response({"error" : "Something went Wrong!"}, status=Status.BAD_REQUEST)
