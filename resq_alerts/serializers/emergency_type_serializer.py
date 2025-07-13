from rest_framework import serializers

class EmergencyTypeSerializer(serializers.Serializer):
    description = serializers.CharField()
    emergency_type = serializers.CharField()