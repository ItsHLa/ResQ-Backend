from rest_framework.views import APIView
from rest_framework.response import Response
from authenticate.serializers.generate_otp_serializer import GenerateOTPSerializer
from utils.encryption_helper import EncryptorHelper
from utils.sending_email_service import OTPService
from utils.status import Status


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
            return Response({"message": "OTP sent successfully"}, status=Status.OK)
        return Response(serializer.errors , status=Status.BAD_REQUEST)
