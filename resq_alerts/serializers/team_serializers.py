from rest_framework import serializers
from utils.encryption_serializer import SerializerBaseEncryptedSerializer
from .reporter_serializers import BaseUserSerializer
from rest_framework import serializers
from resq_alerts.models.alert_model import resqAlerts

class TeamSerializer(SerializerBaseEncryptedSerializer, BaseUserSerializer):
    user = serializers.SerializerMethodField()
    role = serializers.ListField(child=serializers.CharField())
    joined_at = serializers.DateTimeField()
    
    def get_user(self, obj):
        data = self.get_user_info(obj.get("user"))
        user = data.get("user")
        user["photo_url"] = data.get("photo_url")
        user.pop("email")
        user.pop("role")
        return user
    
class TeamStatusSerializer(serializers.Serializer):
    id = serializers.CharField()
    location_id = serializers.CharField()
    status = serializers.ChoiceField(choices=[
        "Team Handled Site",
        "Team On Site",
        "Team Need Backup",
        "No Team on Site"
    ])
    
    def set_status(self, data):
        return resqAlerts.update_team_status(data)