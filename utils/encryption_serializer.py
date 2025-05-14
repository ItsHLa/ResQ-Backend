from rest_framework import serializers
from .encryption_helper import EncryptorHelper

class SerializerBaseEncryptedSerializer(serializers.Serializer):
    ENCRYPTED_FIELDS = None
    def validate(self, attrs):
        attrs = super().validate(attrs)
        if self.ENCRYPTED_FIELDS:
            for field in self.ENCRYPTED_FIELDS:
                if field in attrs and attrs[field]:
                    try:
                        attrs[field] = EncryptorHelper().encrypt_data(attrs[field])
                    except Exception as e:
                        raise serializers.ValidationError(f"Encryption failed for {field}: {str(e)}")
        else:
           attrs = EncryptorHelper().encrypt_data(attrs)
        return attrs
        
  
    def to_representation(self, instance):
        ret = super().to_representation(instance)
        ret = EncryptorHelper().decrypt_data(ret)
        return ret


class ModelBaseEncryptedSerializer(serializers.ModelSerializer):
    
    ENCRYPTED_FIELDS = None
    def validate(self, attrs):
        attrs = super().validate(attrs)
        if self.ENCRYPTED_FIELDS:
            for field in self.ENCRYPTED_FIELDS:
                if field in attrs and attrs[field]:
                    try:
                        attrs[field] = EncryptorHelper().encrypt_data(attrs[field])
                    except Exception as e:
                        raise serializers.ValidationError(f"Encryption failed for {field}: {str(e)}")
        else:
           attrs = EncryptorHelper().encrypt_data(attrs[field])
        return attrs
  
    def to_representation(self, instance):
        ret = super().to_representation(instance)
        ret = EncryptorHelper().decrypt_data(ret)
        return ret

