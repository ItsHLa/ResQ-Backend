from rest_framework import serializers
from .models import AlertManager
from mongo_utils.object_id_field import ObjectIdField

class LocationSeriaizer(serializers.Serializer):
    lon = serializers.CharField()
    lat = serializers.CharField()
    severity = serializers.ChoiceField(choices=["High", "Low", "Medium"])
