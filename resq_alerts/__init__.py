import firebase_admin
from django.conf import settings

if not firebase_admin._apps:
        firebase_admin.initialize_app(settings.CRED)