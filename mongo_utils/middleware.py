# from urllib.parse import parse_qs
# from channels.db import database_sync_to_async
# from rest_framework_simplejwt.tokens import AccessToken
# from django.contrib.auth.models import AnonymousUser
# from django.contrib.auth import get_user_model

# User = get_user_model()

# class JWTAuthMiddleware:
#     """Custom WebSocket Middleware for JWT Authentication"""
    
#     def __init__(self, inner):
#         self.inner = inner

#     async def __call__(self, scope, receive, send):
#         headers = dict(scope.get("headers"))

#         # Extract token from Headers or Query String
#         token = None
#         if b"authorization" in headers:
#             auth_header = headers[b"authorization"].decode()
#             if auth_header.startswith("Bearer "):
#                 token = auth_header.split(" ")[1]
#         elif "token" in parse_qs(scope["query_string"].decode()):
#             token = parse_qs(scope["query_string"].decode())["token"][0]

#         # Authenticate user
#         scope["user"] = AnonymousUser()
#         if token:
#             try:
#                 decoded_token = AccessToken(token)
#                 user = await database_sync_to_async(User.objects.get)(id=decoded_token["user_id"])
#                 scope["user"] = user
#             except Exception as e:
#                 print(f"JWT Error: {e}")

#         return await self.inner(scope, receive, send)


from urllib.parse import parse_qs
from channels.db import database_sync_to_async
from rest_framework_simplejwt.tokens import AccessToken
from django.contrib.auth.models import AnonymousUser
from django.contrib.auth import get_user_model
from authenticate.utils.last_seen_helper import LastSeenHelper

User = get_user_model()

class JWTAuthMiddleware:
    """Custom WebSocket Middleware for JWT Authentication"""

    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        headers = dict(scope.get("headers"))
        token = None

        if b"authorization" in headers:
            auth_header = headers[b"authorization"].decode()
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
        elif "token" in parse_qs(scope["query_string"].decode()):
            token = parse_qs(scope["query_string"].decode())["token"][0]

        scope["user"] = AnonymousUser()

        if token:
            try:
                decoded_token = AccessToken(token)
                user = await database_sync_to_async(User.objects.get)(id=decoded_token["user_id"])
                scope["user"] = user

                
                await database_sync_to_async(LastSeenHelper.update)(user)

            except Exception as e:
                print(f"JWT Error: {e}")

        return await self.inner(scope, receive, send)
