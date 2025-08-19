from datetime import datetime
from rest_framework import serializers
from mongo_utils.object_id_field import ObjectIdField
from profiles.serializers.profile_serializer import ProfileSerializer
from utils.encryption_serializer import SerializerBaseEncryptedSerializer
from authenticate.models import User
from resq_alerts.models.resq_report_model import resqReports
from profiles.models import profiles

class BaseUserSerializer:
    def get_user_info(self, user_id):
        if "Anonymous" in str(user_id):
            return user_id
        try:
            profile = profiles.find_one(
                {"user_id" : user_id},
                { "_id": 0,
                "skills" : 0,})
            data = ProfileSerializer(profile).data
            data["user"].pop("email")
            if("user" in data["user"].pop("role")):
                data["user"].pop("phone_number")
            return  data
        except User.DoesNotExist:
            return {"error": "User not found"}

class GetReporterSerializer(SerializerBaseEncryptedSerializer, BaseUserSerializer):
    ENCRYPTED_FIELDS = ['emergency_type']
    
    id = ObjectIdField(source="_id")
    profile = serializers.SerializerMethodField()
    emergency_type = serializers.ListField(
        child=serializers.CharField(required=False),
        required=False
    )
    sent_at = serializers.DateTimeField(required=False)
    
    def get_profile(self, obj):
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
        validated_data["created_at"] = datetime.now()
        return resqReports.create(validated_data)


    