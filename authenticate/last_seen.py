from rest_framework_simplejwt.authentication import JWTAuthentication

from authenticate.utils.last_seen_helper import LastSeenHelper


class LastSeenJWTAuthentication(JWTAuthentication):
    
    def authenticate(self, request):
        result = super().authenticate(request)
        if(result):
            user,token = result
            LastSeenHelper.update(user)
        return result