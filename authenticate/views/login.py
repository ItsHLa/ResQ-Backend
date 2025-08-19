from rest_framework.views import APIView
from rest_framework.response import Response


from authenticate.serializers.login_serialiser import LoginSerializer
from authenticate.utils.tokens import JWTTokens

from utils.status import Status


class LoginView(APIView):

    def post(self, request, *args, **kwargs):
        data = request.data
        serializer = LoginSerializer(data=data)
        if serializer.is_valid():
            user = serializer.email_exists(serializer.validated_data['email'])
            if serializer.password_isvalid(user,serializer.validated_data['password']):
                audit = serializer.audit_login(user=user,request=request)
                if not audit:
                    return Response({"msg" : "Something Went Wrong, Try Again Later..."}, status=Status.BAD_REQUEST)
                user.is_active = True
                user.save()
                tokens = JWTTokens.genarate_tokens(user)
                
                return Response({
                        "msg" : f" Hello {user.username} ",
                        'refresh':tokens["refresh"],
                        "access":tokens["access"]}, status=Status.OK)
        return Response(serializer.errors, status=Status.BAD_REQUEST)
    

