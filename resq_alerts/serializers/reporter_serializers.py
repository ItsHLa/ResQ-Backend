from rest_framework import serializers
from utils.encryption_serializer import SerializerBaseEncryptedSerializer
from authenticate.serializers import UserInfoSerializer
from authenticate.models import User

class BaseUserSerializer:
    def get_user_info(self, user_id):
        if "Anonymous" in str(user_id):
            return user_id
        try:
            user = User.objects.get(id=user_id)
            return UserInfoSerializer(user).data
        except User.DoesNotExist:
            return {"error": "User not found"}

class ReporterSerializer(SerializerBaseEncryptedSerializer, BaseUserSerializer):
    ENCRYPTED_FIELDS = ['tags', 'emergency_type']
    
    user = serializers.SerializerMethodField()
    emergency_type = serializers.ListField(
        child=serializers.CharField(required=False),
        required=False
    )
    sent_at = serializers.DateTimeField()
    
    def get_user(self, obj):
        return self.get_user_info(obj["user"])