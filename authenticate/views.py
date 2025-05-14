from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from authenticate.models import User
from authenticate.serializers import PasswordResetConfirmSerializer, ChangePasswordSerializer, GenerateOTPSerializer, LogOutSerializer, LoginSerializer, SignUpSerializer
from authenticate.utils.OTP import OTP, OTPManager
from authenticate.utils.tokens import JWTTokens
from utils.encryption_helper import EncryptorHelper
from utils.sending_email_service import OTPService
from utils.status import Status
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_str

from django.conf import settings


import logging
logging.basicConfig(level=logging.DEBUG)

# signup via gmail 






# done
class GenerateOTPView(APIView):
    
    def post(self, request, purpose, *args, **kwargs):
        email = request.data
        serializer = GenerateOTPSerializer(data = email)
        if serializer.is_valid():
            serializer.validated_data["purpose"] = purpose
            otp = serializer.save()
            email = EncryptorHelper().decrypt_data(serializer.validated_data["email"])
            OTPService.sendOTPByEmail(
                purpose= purpose,
                email =email ,
                code= otp.code)
            response = {"message": "OTP sent successfully"}
            if (purpose == "reset"):
                uid = urlsafe_base64_encode(force_str(serializer.validated_data["email"]).encode())
                response["uid"] = uid
            return Response(response, status=Status.OK)
        return Response(serializer.errors , status=Status.BAD_REQUEST)

# done
class SignUpView(APIView):
    
    def post(self, request, role, *args, **kwargs):
        data = request.data
        serializer = SignUpSerializer(data=data)
        if serializer.is_valid():
            serializer.validated_data['role'] = role
            if serializer.validate_user_password(
                password=serializer.validated_data["password"]):
                otp = serializer.validated_data.pop('otp')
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

#done
class LoginView(APIView):

    def post(self, request, *args, **kwargs):
        data = request.data
        serializer = LoginSerializer(data=data)
        if serializer.is_valid():
            
            user = serializer.email_exists(serializer.validated_data['email'])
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
            if serializer.validate_password(user=user,validated_data= serializer.validated_data):
                if serializer.save(user=user,new_password= serializer.validated_data["new_password"]):
                    return Response({"msg" : "Your password has been changed "},status=Status.OK)
                return Response({"msg" : "Sorry something went wrong , please try again"},status=Status.BAD_REQUEST)
        return Response(serializer.errors,status=Status.BAD_REQUEST)
 

    
    
#done                   
class PasswordResetConfirmView(APIView):
    def post(self, request, uid):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.validate_password(
            new_password= serializer.validated_data["new_password"],
            confirm_password=serializer.validated_data["confirm_password"],)
        
        succes = serializer.reset_password(
            validated_data=serializer.validated_data,
            uid=uid)
        if succes:
            return Response({"msg": "Password reset successful"}, status=Status.OK)
        else:               
                return Response({"error": "Something went wrong"}, status=Status.OK)
            