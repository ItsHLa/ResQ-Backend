from rest_framework.views import APIView
from rest_framework.response import Response

from authenticate.serializers.sign_up_serializer import SignUpSerializer
from authenticate.utils.tokens import JWTTokens

from utils.status import Status


class SignUpView(APIView):
    
    def post(self, request, role, *args, **kwargs):
        data = request.data
        serializer = SignUpSerializer(data=data)
        if serializer.is_valid():
            serializer.validated_data['role'] = role
            if serializer.validate_user_password(
                password=serializer.validated_data["password"]):
                otp = serializer.validated_data.pop('otp')
                if serializer.validate_data(serializer.validated_data):
                     if serializer.verify_otp(
                    email=serializer.validated_data["email"],
                    code=otp):
                        user = serializer.save()
                        tokens = JWTTokens.genarate_tokens(user)
                        return Response({
                            "msg" : f" Hello {user.username} ",
                            'refresh':tokens["refresh"],
                            "access":tokens["access"]}, status=Status.OK)
        return Response(serializer.errors , status=Status.BAD_REQUEST)

