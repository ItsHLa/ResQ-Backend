from rest_framework import serializers
from mongo_utils.object_id_field import ObjectIdField
from utils.encryption_serializer import SerializerBaseEncryptedSerializer
from authenticate.serializers import UserInfoSerializer
from authenticate.models import User
from resq_alerts.models.resq_report_model import resqReports

class BaseUserSerializer:
    def get_user_info(self, user_id):
        if "Anonymous" in str(user_id):
            return user_id
        try:
            user = User.objects.get(id=user_id)
            return UserInfoSerializer(user).data
        except User.DoesNotExist:
            return {"error": "User not found"}

class GetReporterSerializer(SerializerBaseEncryptedSerializer, BaseUserSerializer):
    ENCRYPTED_FIELDS = ['emergency_type']
    
    
    id = ObjectIdField(source="_id",required=False)
    user = serializers.SerializerMethodField()
    emergency_type = serializers.ListField(
        child=serializers.CharField(required=False),
        required=False
    )
    updated_at = serializers.DateTimeField()
    
    def get_user(self, obj):
        return self.get_user_info(obj["user"])
    
class ReporterSerializer(SerializerBaseEncryptedSerializer, BaseUserSerializer):
    ENCRYPTED_FIELDS = ['emergency_type']
    
    user = serializers.JSONField(required=False)
    emergency_type = serializers.ListField(
        child=serializers.CharField(required=False),
        required=False
    )
    report_danger_level = serializers.FloatField()
    sent_at = serializers.DateTimeField()
    
    def create(self, validated_data):
        return resqReports.create(validated_data)