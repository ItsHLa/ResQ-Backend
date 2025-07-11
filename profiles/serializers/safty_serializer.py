from profiles.serializers.profile_serializer import ProfileSerializer
from rest_framework import serializers

class SaftySerializer(serializers.Serializer):
    
    profile  = serializers.SerializerMethodField()
    
    def get_profile(self, obj):
        id = obj["my_safty"]
        return ProfileSerializer()

