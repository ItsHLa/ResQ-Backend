from rest_framework import serializers

from authenticate.utils.auth_audit import AuthAuditing


class AuthAuditingSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = AuthAuditing
        fields = ["created_at" , "action", "ip_address"]