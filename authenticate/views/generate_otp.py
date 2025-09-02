from rest_framework.views import APIView
from rest_framework.response import Response
from authenticate.models import User
from authenticate.serializers.generate_otp_serializer import GenerateOTPSerializer
from authenticate.tasks import send_email
from utils.encryption_helper import EncryptorHelper
from utils.sending_email_service import OTPService
from utils.status import Status


class GenerateOTPView(APIView):
   
    def post(self, request, purpose, *args, **kwargs):
        email = request.data
        serializer = GenerateOTPSerializer(data = email)
        if serializer.is_valid():
            dec_email = serializer.validated_data["email"]
            email = EncryptorHelper().decrypt_data(dec_email)
            if User.objects.filter(email = dec_email).exists() and purpose == "signup":
                return Response({"error" : "User With This Email Exists"} , status=Status.BAD_REQUEST)
            serializer.validated_data["purpose"] = purpose
            otp = serializer.save()
            
            int = send_email.delay(email, purpose, otp.code)
            if int == 1:
                return Response({"message": "OTP sent successfully"}, status=Status.OK)
            else:
                return Response({"error" : "Something Went Wrong Try Again Later"} , status=Status.BAD_REQUEST)
        return Response(serializer.errors , status=Status.BAD_REQUEST)
