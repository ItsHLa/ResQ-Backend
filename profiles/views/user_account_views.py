from rest_framework.response import Response
from authenticate.models import User
from authenticate.serializers.user_info_serializer import UserInfoSerializer
from profiles.serializers.profile_serializer import ProfileSerializer
from profiles.serializers.safty_serializer import SaftySerializer
from utils.encryption_helper import EncryptorHelper
from utils.status import Status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from profiles.models import profiles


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
        data = request.data
        serializer = UserInfoSerializer(instance=user, data=data)
        if serializer.is_valid():
            if serializer.validate_data(
                instance=user,
                validated_data=serializer.validated_data):
                instance = serializer.save()
                return Response(serializer.data, status=Status.OK)
        return Response(serializer.errors, status=Status.BAD_REQUEST)
    
    def get(self, request): 
        id = request.user.id
        search_query = request.GET.get("q",None)
        if not search_query:
            return Response({"error" : "Search query Cant be empty"}, status=Status.OK)
      
        close_ids = list(profiles.find_one(
            query={"user_id" : id},
            projection={"my_safty" : 1}
        )["my_safty"])

        users_ids = list(User.objects.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=EncryptorHelper().encrypt_data(search_query)) |
            Q(last_name__icontains=EncryptorHelper().encrypt_data(search_query))
        ).exclude(
            Q(pk=request.user.id) |
            Q(is_superuser = True) |
            Q(pk__in =close_ids) |
            Q(is_active =False)
            ).values_list("pk", flat = True))
        print(users_ids)
        users = profiles.find({"user_id" : {"$in" : users_ids},}, {"user_id" : 1, "photo_url":1, "status":1, "last_location":1})
       
        serializer = SaftySerializer(users, many=True)
        return Response(serializer.data, status=Status.OK)
