from datetime import datetime
from enum import Enum
from mongo_utils.pymongo_manager import PyMongoManager
from typing import List


class TeamStatus(Enum):
    AREA_HANDLED = 0
    ON_SITE = 1
    ASSISTANCE_REQUIRED = 2
    NO_TEAM_ON_SITE = 3
    def __init__(self, code: int):
        self.code = code  

# class DangerLevel(Enum):
#     """Represents danger levels and their assigned response teams."""
#     SAFE = (0, ["Communication Team"])
#     INJURED = (1, ["Medical Team"])
#     MEDICAL_EMERGENCY = (2, ["Medical Team"])
#     MISSING_PERSON = (2, ["Community Outreach"])  
#     COLLAPSED_BUILDING = (3, ["First Responders", "Engineering Team"])
#     TRAPPED = (4, ["First Responders"])
#     FIRE_AFTERSHOCK = (4, ["Engineering Team", "First Responders"]) 
#     NEED_RESCUE = (4, ["First Responders"])

#     def __init__(self, code: int, teams: List[str]):
#         self.code = code  
#         self.teams = teams  

class AlertManager(PyMongoManager):
    
    def create_alert(self, data):   
        update = {
                "$inc" : {
                    "count" : 1,
                    "danger_total": data["danger_level"]
                },
                "$addToSet" :{"tags" :{ "$each": data["tags"] }},
                "$push": {  
                    "info": {  
                        "user": data["user"],
                        "emergency_type": data["emergency_type"],
                        "timestamp": datetime.now()}},
                "$set" :{
                    "last_updated" : datetime.now()
                },
                "$setOnInsert" : {
                    "status" : TeamStatus.NO_TEAM_ON_SITE.code,
                    "created_at" : datetime.now()}
            }
        return self.update(
            filter = {"location" : data["location"]},
            updated_data = update,
            upsert=True)
        
    def update_team_status(self,  data):
        return self.update(
           filter = {"_id":data["_id"]},
           updated_data = {"$set" : {"status" :data["status"]}})
    

    def get_alerts(self, skills, coordinates, max_distance=1000, limit=50):
        
        print(skills)
        print(coordinates)
        
        pipeline = [
            {
            "$geoNear": {
                "near": {
                    "type": "Point",
                    "coordinates": coordinates
                },
                "distanceField": "distance",  
                "maxDistance": max_distance,  
                "spherical": True,
                "key" : "location.coordinates"  ,
                "query": {"tags": {"$in": skills}}
            }
        }, 
        {
            "$addFields": {
                "avg_danger": {
                    "$ifNull": [{"$divide": ["$danger_total", "$count"]}, 0]
                }
            }
        },
        {
            "$sort": {
                "distance": 1,
                "avg_danger": 1,
                "count": 1,
                "team_status": 1
            }
        },
        {
            "$project": {
                "_id": 1,
                "status": 1,
                "distance": 1,
                "location" :1,
                "avg_danger": 1,
                "damaged_users": {"$size": "$info"},
                "tags": 1
            }
        }
    ]
    
        alerts = list(self.aggregate(pipeline))
        print(alerts)
   
    
        return  self.aggregate(pipeline)

resqAlerts = AlertManager(collection_name="resq_alerts")
resqEmergency = PyMongoManager(collection_name="resq_alert_config")

resqAlerts.create_indexes([
    ( "location.coordinates", "2dsphere" ),
    ("team_status", -1),
    ("avg_danger", -1),
    ("tags", 1),  
    ("last_updated", -1)  
])
