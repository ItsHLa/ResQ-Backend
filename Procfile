web: python manage.py collectstatic --noinput&&daphne ResQ.asgi:application --port $PORT --bind 0.0.0.0 
beat:  celery -A ResQ beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler
worker: celery -A ResQ worker --loglevel=info --without-heartbeat --without-mingle --without-gossip --max-memory-per-child=250000 --concurrency=2
