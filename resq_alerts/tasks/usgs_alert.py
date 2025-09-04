from celery import shared_task
from ResQ import settings
from resq_alerts.tasks.auto_create_report import auto_create_report_for_near_by_places
from utils.firebase import FireBase
from utils.usgs_helper import SyriaEarthquakeFetcher


@shared_task
def usgs_alerts():
    
    # if settings.SIMULATE_QUAKE :
    #     quakes = SyriaEarthquakeFetcher.fetch()
    #     quakes = [quakes[0]]
    # else:
    quakes = SyriaEarthquakeFetcher.get_news(filter_syria=True)
        
    if quakes :      
    
        alerts = auto_create_report_for_near_by_places.delay(quakes) 
        status = FireBase.send_notification_all_users(
            topic="alert",
            title="⚠️ Earthquake Alert ",
            body="We just detected shaking near your area. Confirm Your Status NOW")
        if status :
            return  alerts