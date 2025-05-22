from rest_framework import serializers

from mongo_utils.object_id_field import ObjectIdField

class SaftyModuleSerializer(serializers.Serializer):
    id = ObjectIdField(source="_id")
    phase = serializers.CharField()
    about = serializers.CharField()
    image = serializers.CharField(required = False)
    description = serializers.CharField()
    tips = serializers.ListField(required = False)
    
    
class FirstAidModuleSerializer(serializers.Serializer):
    id = ObjectIdField(source="_id")
    topic = serializers.CharField()
    first_aid_procedures = serializers.DictField(required = False)