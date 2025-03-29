from abc import ABC
from rest_framework_simplejwt.tokens import RefreshToken

class JWTTokens(ABC):
    @classmethod
    def genarate_tokens(cls ,user):
        refresh = RefreshToken.for_user(user)
        return { "refresh" : str(refresh),
                 "access":str(refresh.access_token) }
        
    @classmethod
    def blacklist_token(cls , token):
        refresh = RefreshToken(token)
        refresh.blacklist()
        

    
    
           