from rest_framework import serializers

from authenticate.utils.auth_audit import AuthAuditing



class LogOutSerializer(serializers.Serializer):
    refresh = serializers.CharField()
    
    

    def audit_log_out(self,user, request):
        return AuthAuditing.objects.audit(
            request=request,
            user = user,
            action = "Logged out"
        )