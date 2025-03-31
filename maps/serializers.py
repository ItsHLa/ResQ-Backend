from rest_framework import serializers

class SuggestPathSerializer(serializers.Serializer):
    lat = serializers.CharField()
    lon = serializers.CharField()

class ClosestPathSerializer(serializers.Serializer):
    start = serializers.ListField(child = serializers.CharField())
    end = serializers.ListField(child = serializers.CharField())
    




    
