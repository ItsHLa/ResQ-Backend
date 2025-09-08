from datetime import datetime
from bson import ObjectId
from celery import shared_task
from pymongo import InsertOne, UpdateOne
from ResQ import settings
from resq_maps.models import resqPlaces 
from resq_alerts.models.emergency_type_models import resqEmergency
from resq_alerts.models.alert_model import resqAlerts
from profiles.models import profiles

@shared_task
def process_single_quake(quake, emergency):
    
    operations = []
    R = 25 * quake["mag"]
   
    if settings.SIMULATE_QUAKE :
        coordinates = {"lat": 35.5233017,"lon": 35.7773024}
    else:
        coordinates = {"lat": quake["lat"], "lon": quake["lon"]}
    
    places = list(resqPlaces.get_nearby_places(
        coordinates=coordinates, 
        max_distance=R
    ))
    
    print(len(places))
    
    for place in places:
        
        profiles.update_all(
            {"location._id" : place["_id"]},
            {"$set" : {"status": "Unsafe"}})
        
        rank, damaged_users = resqAlerts.calculate_rank(
            avg_danger=4,
            id=place["_id"]
        )
        
        operations.append(UpdateOne(
    {
        "location._id": place["_id"]  },
    {
        "$set": {
            "rank": rank,
            "danger_level": resqAlerts.categorize_situation(rank),
            "damaged_users": damaged_users,
            "location": {
                "_id": place["_id"],
                'coordinates': place["coordinates"],
                'display_name': place["display_name"],
            },
            "tags": emergency.get("tags", []),
            "created_at": datetime.now()
        }
    },
    upsert=True  
))
    
    if operations:
        result = resqAlerts.collection.bulk_write(operations, ordered=False)
        return result.inserted_count
    
    return 0

@shared_task
def auto_create_report_for_near_by_places(quakes):
    
    from celery import group
    
    emergency = resqEmergency.get_emergency_type({"emergency_type": ["Trapped"]})
    
    # create subprocess for each quake
    tasks = [process_single_quake.s(quake, emergency) for quake in quakes]
    
    # execute process in parallel
    job = group(tasks)
    result = job.apply_async()
    
    return {
        "task_id": result.id,
        "message": f"Quakes: {len(quakes)} ",
        "emergency_type": "Trapped"
    }