from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from authenticate.models import User
from authenticate.serializers import ChangePasswordSerializer, GenerateOTPSerializer, LogOutSerializer, LoginSerializer, SignUpSerializer
from authenticate.utils.OTP import OTP
from authenticate.utils.tokens import JWTTokens
from utils.sending_email_service import OTPService
from utils.status import Status
from django.utils import timezone


import logging
logging.basicConfig(level=logging.DEBUG)

# signup via gmail 

# done
class GenerateOTPView(APIView):
    
    def post(self, request, *args, **kwargs):
        email = request.data
        serializer = GenerateOTPSerializer(data = email)
        if serializer.is_valid():
                otp = OTP.objects.create(
                email = serializer.validated_data["email"],
                expiry= timezone.now()+timezone.timedelta(minutes=7))
                OTPService.sendOTPByEmail(
                    email = serializer.validated_data["email"],
                    code= otp.code
                    )
                return Response({"message": "OTP sent successfully"}, status=Status.OK)
        return Response(serializer.errors , status=Status.BAD_REQUEST)

# done
class SignUpView(APIView):
    
    def post(self, request, *args, **kwargs):
        data = request.data
        serializer = SignUpSerializer(data=data)
        
        # validate data 
        if serializer.is_valid():
            # get the latest OTP
            otp = OTP.objects.filter(email=serializer.validated_data['email']).order_by("-created").first()
            # check if code is expired
            serializer.check_otp(otp,serializer.validated_data["otp"])
            user = serializer.save()
            otp.delete()
            tokens = JWTTokens.genarate_tokens(user)
            return Response({
                        "msg" : f" Hello {user.username} ",
                        'refresh':tokens["refresh"],
                        "access":tokens["access"]}, status=Status.OK)
        return Response(serializer.errors , status=Status.BAD_REQUEST)

#done
class LoginView(APIView):

    def post(self, request, *args, **kwargs):
        data = request.data
        serializer = LoginSerializer(data=data)
        if serializer.is_valid():
            method = serializer.loginMethod(serializer.validated_data['method'])
            user = serializer.getUserByMethod(method, serializer.validated_data['method'])
            if serializer.password_isvalid(user,serializer.validated_data['password']):
                tokens = JWTTokens.genarate_tokens(user)
                return Response({
                        "msg" : f" Hello {user.username} ",
                        'refresh':tokens["refresh"],
                        "access":tokens["access"]}, status=Status.OK)
        return Response(serializer.errors, status=Status.BAD_REQUEST)
    
#done 
class LogOutView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, *args, **kwargs):
        user = request.user
        refresh = request.data
        serializer = LogOutSerializer(data=refresh)
        if serializer.is_valid():
            
            # blacklist token
            JWTTokens.blacklist_token(refresh['refresh'])
            
            return Response({"msg" : "You have logged Out ,its sad to see you go"}, status=Status.OK)
        return Response(serializer.errors, status=Status.OK)

#done  
class ChangePasswordView(APIView):
    
    permission_classes = [IsAuthenticated]
    
    def post(self, request, *args, **kwargs):
        user = request.user
        data = request.data
        serializer = ChangePasswordSerializer(data=data)
        if serializer.is_valid():
            if serializer.change_password(user,serializer.validated_data):
                return Response({"msg" : "Your password has been changed "},status=Status.OK)
            return Response({"msg" : "Sorry something went wrong , please try again"},status=Status.BAD_REQUEST)
        return Response(serializer.errors,status=Status.BAD_REQUEST)