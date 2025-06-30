import os
import django
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ResQ.settings')

django.setup()
django_application = get_asgi_application()

from channels.routing import ProtocolTypeRouter, URLRouter


def get_websocket_app():
    from mongo_utils.middleware import JWTAuthMiddleware
    from resq_alerts.a_routing import a_routing
    # from resq_notification.notification_urls import n_routing
    return JWTAuthMiddleware(URLRouter(a_routing))

application = ProtocolTypeRouter({
    "http": django_application,
    "websocket": get_websocket_app()
})