from rest_framework import serializers

class SuggestPathSerializer(serializers.Serializer):
    lat = serializers.FloatField()
    lon = serializers.FloatField()

class ClosestPathSerializer(serializers.Serializer):
    start = serializers.DictField(child = serializers.FloatField())
    end = serializers.DictField(child = serializers.FloatField())
    
    




    
