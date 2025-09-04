from celery import shared_task
from resq_alerts.tasks.auto_create_report import auto_create_report_for_near_by_places
from utils.firebase import FireBase
from utils.usgs_helper import SyriaEarthquakeFetcher


@shared_task
def usgs_alerts():
    earthquakes = SyriaEarthquakeFetcher.get_news(filter_syria=True, hours_limit=8)
    # for Testing
    # earthquakes = SyriaEarthquakeFetcher.fetch()
    if earthquakes :      
    
        alerts = auto_create_report_for_near_by_places.delay(earthquakes)
         
        status = FireBase.send_notification_all_users(
            topic="alert",
            title="⚠️ Earthquake Alert ",
            body="We just detected shaking near your area. Confirm Your Status NOW")
        if status :
            return  alerts