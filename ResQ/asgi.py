import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ResQ.settings')

from channels.routing import ProtocolTypeRouter, URLRouter
from mongo_utils.middleware import JWTAuthMiddleware
from resq_alerts.a_routing import a_routing
application = ProtocolTypeRouter(
    {
        "http" : get_asgi_application(),
        "websocket" : JWTAuthMiddleware(
            URLRouter(
                a_routing
            ))
    }
)

