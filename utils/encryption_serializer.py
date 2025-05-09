from rest_framework import serializers
from .encryption_helper import EncryptorHelper

class BaseEncryptedSerializer(serializers.Serializer):
  
    def to_representation(self, instance):
        ret = super().to_representation(instance)
        ret = EncryptorHelper().decrypt_data(ret)
        return ret

