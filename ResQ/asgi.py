"""
ASGI config for ResQ project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.1/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from mongo_utils.middleware import JWTAuthMiddleware
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ResQ.settings')
from resq_alerts.a_routing import a_routing
application = ProtocolTypeRouter(
    {
        "http" : get_asgi_application(),
        "websocket" : JWTAuthMiddleware(
            URLRouter(
                a_routing
            )
                                        )
    }
)

