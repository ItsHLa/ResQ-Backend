from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from authenticate.serializers.change_password_serializer import ChangePasswordSerializer
from utils.status import Status



class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, *args, **kwargs):
        user = request.user
        data = request.data
        serializer = ChangePasswordSerializer(data=data)
        if serializer.is_valid():
            if serializer.validate_password(user=user,validated_data= serializer.validated_data):
                if serializer.save(user=user,new_password= serializer.validated_data["new_password"]):
                    return Response({"msg" : "Your password has been changed "},status=Status.OK)
                return Response({"msg" : "Sorry something went wrong , please try again"},status=Status.BAD_REQUEST)
        return Response(serializer.errors,status=Status.BAD_REQUEST)
 


    

