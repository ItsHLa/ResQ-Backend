
release: python manage.py migrate  

web: daphne ResQ.asgi:application --port $PORT --bind 0.0.0.0  

celery_worker: celery -A ResQ worker --loglevel=info --without-heartbeat --without-mingle --without-gossip --max-memory-per-child=250000 --concurrency=2
celery_beat: celery -A ResQ beat --loglevel=info --scheduler redbeat.RedBeatScheduler