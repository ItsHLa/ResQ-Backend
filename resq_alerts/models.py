from datetime import datetime
from enum import Enum
from venv import logger
from pymongo import GEOSPHERE
from shapely import Point
from mongo_utils.pymongo_manager import PyMongoManager
from utils.encryption_helper import EncryptorHelper
from typing import List, Tuple

resq_alerts = PyMongoManager(collection_name="resq_alerts")
resq_alerts.create_indexes([
    ("coordinates", "2dsphere"),
    ("team_status", -1),
    ("avg_danger", -1),
    ("tags", 1),  
    ("last_updated", -1)  
])

class TeamStatus(Enum):
    AREA_HANDLED = 0
    ON_SITE = 1
    ASSISTANCE_REQUIRED = 2
    NO_TEAM_ON_SITE = 3
    def __init__(self, code: int):
        self.code = code  

class DangerLevel(Enum):
    """Represents danger levels and their assigned response teams."""
    SAFE = (0, ["Communication Team"])
    INJURED = (1, ["Medical Team"])
    MEDICAL_EMERGENCY = (2, ["Medical Team"])
    MISSING_PERSON = (2, ["Community Outreach"])  # Same priority as MEDICAL_EMERGENCY
    COLLAPSED_BUILDING = (3, ["First Responders", "Engineering Team"])
    TRAPPED = (4, ["First Responders"])
    FIRE_AFTERSHOCK = (4, ["Engineering Team", "First Responders"])  # Same priority as TRAPPED
    NEED_RESCUE = (4, ["First Responders"])

    def __init__(self, code: int, teams: List[str]):
        self.code = code  
        self.teams = teams  

class AlertManager:
    
    @classmethod
    def create_alert(cls, data):
        update = {
                "$inc" : {
                    "count" : 1,
                    "danger_total": data["danger_level"]
                },
                "$addToSet" :{"tags" :{ "$each": data["tags"] }},
                "$push": {  
                    "info": {  
                        "damaged_users": data["user_id"],
                        "emergency_type": data["emergency_type"],
                        "timestamp": datetime.now()  
                        }},
                "$set" :{
                    "last_updated" : datetime.now()
                },
                "$setOnInsert" : {
                    "status" : TeamStatus.NO_TEAM_ON_SITE.code,
                    "location" : data["location"],
                    "created_at" : datetime.now()
                }
            }
        return resq_alerts.update(
            filter = {'coordinates': [float(data['lat']),float(data['lon'])]},
            updated_data = update,
            upsert=True)
        
    @classmethod
    def update_team_status(self,  data):
        return resq_alerts.update(
           filter = {"_id":data["_id"]},
           updated_data = {"$set" : {"status" :data["status"]}})
    
    
    @classmethod
    def get_alerts(cls, tags, user, max_distance=1000, limit=50):
       pipeline = [
    {"$geoNear": {
            "near": {
                "type": "Point",
                "coordinates": user
            },
            "distanceField": "distance",
            "maxDistance": max_distance,
            "spherical": True,
            "key": "coordinates"}},
    {"$match": {
                "tags": {"$in": tags} }},
    {"$addFields": {
            "avg_danger": {
                "$ifNull": [
                    {"$divide": ["$danger_total", "$count"]},
                    0
                ]},}},
    {"$sort": {
        "distance": 1,
        "avg_danger": 1,
        "count" : 1,
        "team_status": 1}},
    {"$project": {
        "_id": 1,
        "status": 1,
        "location": 1,
        "coordinates": 1,
        "avg_danger": 1,
        "info" : 1,
        "count" :1,
        "tags": 1,
        "distance": 1}}]
       
       return list(resq_alerts.collection.aggregate(pipeline))
     
            
    
class TeamStatusManager : 
    _TEAM_STATUS = [
        "Area Handled" ,
        "On Site",
        "Assistance Required",
        "No Team on Site" 
    ]
    
    @classmethod
    def set_team_status(cls, status):
        return cls._TEAM_STATUS.index(status)
    
    @classmethod
    def get_team_status(cls, status):
        return cls._TEAM_STATUS[status]