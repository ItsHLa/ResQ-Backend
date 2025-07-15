from rest_framework import serializers
from mongo_utils.object_id_field import ObjectIdField
from resq_alerts.serializers.reporter_serializers import ReporterSerializer
from resq_alerts.serializers.team_serializers import TeamSerializer
from utils.encryption_serializer import SerializerBaseEncryptedSerializer
from resq_alerts.models.alert_model import resqAlerts

class AlertSerializer(SerializerBaseEncryptedSerializer):
    ENCRYPTED_FIELDS = ['tags', 'emergency_type']
    
    # user = serializers.JSONField(required=False)
    # emergency_type = serializers.ListField(
    #     child=serializers.CharField(required=False),
    #     required=False
    # )
    tags = serializers.ListField(required=False)
    total_danger = serializers.FloatField(required=False)
    
    def create(self, validated_data):
        print(validated_data)
        return resqAlerts.create_alert(validated_data)
    
class AlertInfoSerializer(SerializerBaseEncryptedSerializer):
    ENCRYPTED_FIELDS = ['tags', 'emergency_type']
    
    id = ObjectIdField(source="_id",required=False)
    info = serializers.ListField(child=ReporterSerializer(), required=False)
    team = serializers.ListField(child=TeamSerializer(), required=False)
    team_num = serializers.IntegerField(required=False)
    
    