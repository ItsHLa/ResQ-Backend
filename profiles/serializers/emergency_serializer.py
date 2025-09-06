from rest_framework import serializers
from mongo_utils.object_id_field import ObjectIdField
from profiles.models import  profiles
from utils.encryption_serializer import SerializerBaseEncryptedSerializer

    
class EmergencyInfoSerializer(SerializerBaseEncryptedSerializer):
    skills = serializers.ListField()

    
    def update(self, instance, validated_data, **kwarg):
        
        profiles.update(
            filter = {"_id": instance["_id"]},
            updated_data = {"$addToSet": {"skills" : {"$each" : validated_data.get("skills", [])}}}
        )
        instance.update(validated_data)
        return instance

class GetTeamSkillsSerializer(SerializerBaseEncryptedSerializer):
    id = ObjectIdField(source="_id", required=False)
    team_name = serializers.CharField()
    core_function = serializers.CharField()
