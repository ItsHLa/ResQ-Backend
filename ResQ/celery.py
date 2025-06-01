import os
from celery import Celery


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ResQ.settings')

app = Celery('ResQ')
app.config_from_object('django.conf:settings', namespace='CELERY')


try:
    app.control.inspect().ping()
except Exception as e:
    print(f"Failed to connect to broker: {e}")

app.autodiscover_tasks()