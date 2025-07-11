from rest_framework.views import APIView
from rest_framework.response import Response
from authenticate.serializers.reset_password_serializer import PasswordResetConfirmSerializer
from utils.status import Status



class PasswordResetConfirmView(APIView):
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.validate_password(
            new_password= serializer.validated_data["new_password"],
            confirm_password=serializer.validated_data["confirm_password"],)
        
        succes = serializer.reset_password(validated_data=serializer.validated_data)
        if succes:
            return Response({"msg": "Password reset successful"}, status=Status.OK)
        else:               
            return Response({"error": "Something went wrong"}, status=Status.BAD_REQUEST)
            
 


    

