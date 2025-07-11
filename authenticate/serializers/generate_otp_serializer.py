
from django.utils import timezone
from rest_framework import serializers
from authenticate.utils.OTP import OTP
from utils.encryption_serializer import SerializerBaseEncryptedSerializer


class GenerateOTPSerializer(SerializerBaseEncryptedSerializer):
    ENCRYPTED_FIELDS = [ "email"]
    email = serializers.CharField(max_length = 50)
    
    def create(self, validated_data):
        
        return OTP.objects.create(
            purpose = validated_data["purpose"],
            email = validated_data["email"],
            expiry= timezone.now()+timezone.timedelta(minutes=7))
    