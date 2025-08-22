from celery import shared_task
from utils.firebase import FireBase
from utils.usgs_helper import SyriaEarthquakeFetcher


@shared_task
def usgs_alerts():
    earthquakes = SyriaEarthquakeFetcher.get_news(filter_syria=True)
    if earthquakes :      
        status = FireBase.send_notification_all_users(
            topic="alert",
            title="⚠️ Earthquake Alert ",
            body="We just detected shaking near your area. Confirm Your Status NOW")
        if status :
                return earthquakes