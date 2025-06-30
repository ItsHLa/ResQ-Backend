from datetime import datetime
from enum import Enum

from bson import ObjectId
from mongo_utils.pymongo_manager import PyMongoManager
from profiles.models import profiles


class TeamStatus(Enum):
    AREA_HANDLED = 0
    ON_SITE = 1
    ASSISTANCE_REQUIRED = 2
    NO_TEAM_ON_SITE = 3
    def __init__(self, code: int):
        self.code = code  

 

class AlertManager(PyMongoManager):
    
    def create_alert(self, data):  
        current_time = datetime.now() 
        update = {
                "$inc" : {
                    "count" : 1,
                    "danger_total": data["danger_level"]},
                "$addToSet" :{
                    "tags" :{ "$each": data["tags"] },
                    "info": {  
                        "user": data["user"],
                        "emergency_type":  data["emergency_type"] ,
                        "sent_at":current_time }},
                "$set" :{"updated_at" : current_time},
                "$setOnInsert" : {
                    "num_members":len(data["tags"])*5,
                    "team": [],
                    "status" : TeamStatus.NO_TEAM_ON_SITE.code}}
        return self.update(
            filter = {"location" : data["location"]},
            updated_data = update,
            upsert=True)
    
    def update_team_status(self, data):
        action=TeamStatus[data["status"].upper().replace(" ","_")]
        query , updated_data, upsert=None,None,True
        if(action ==TeamStatus.AREA_HANDLED):
            query , updated_data = self._mark_as_handled(data)
        if(action ==TeamStatus.ASSISTANCE_REQUIRED):
            query , updated_data = self._request_assistance(data)
        if(action ==TeamStatus.ON_SITE):
            query , updated_data = self._add_team_member(data)
            upsert = False
        return self.update(query,updated_data,upsert)
    
    def _add_team_member(self, data):
        skills = profiles.get_skills(data["user_id"])
        query= {
               "_id":ObjectId(data["id"]),
               "team.user_id": {"$ne":data["user_id"]},
               "$expr":{"$lt":[{"$size":"$team"},"$num_members"]}}
        data= {"$set" : {"status" :TeamStatus.ON_SITE.code},
                "$addToSet" : {
                   "team":
                       {"user_id":data["user_id"],
                        "role":skills,
                        "joined_at": datetime.now()}}}
        return query,data
    
    def _request_assistance(self, data):
        query = {"_id" : ObjectId(data["id"])}
        alert = self.find_one(query)
        additional_members_needed = len(alert["tags"])*5
        data = {
            "$inc":{"num_members":additional_members_needed},
            "$set":{"status": TeamStatus.ASSISTANCE_REQUIRED.code}}
        return query,data
        
    def _mark_as_handled(self, data):
        print(data)
        query = {"_id" : ObjectId(data["id"])}
        data = {"$set":{"status":TeamStatus.AREA_HANDLED.code}}
        return query,data
        
    def get_nearby_alerts(self, skills, coordinates, max_distance=1000, limit=50):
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
                },
                "member_count":{"$size":"$team"}
            }
        },
        {
            "$sort": {
                "avg_danger": -1,
                "status": -1,
                "member_count": 1,
                "count": -1,
                "distance": 1, 
            }
        },
        {
            "$project": {
                "_id": 1,
                "status": 1,
                "distance": 1,
                "location" :1,
                "avg_danger": 1,
                "team":1,
                "damaged_users": {"$size": "$info"},
                "tags": 1,
                "updated_at":1
            }
        }
    ]
        
        return  self.aggregate(pipeline)


class EmergencyTypeManager(PyMongoManager):
    
  def get_emergency_type(self, data):
    pipeline = [
        {"$match": {"emergency_type": {"$in": data["emergency_type"]}}},
        {"$group": {
            "_id": None,
            "emergency_types": {"$addToSet": "$emergency_type"},
            "total_danger_sum": {"$sum": "$emergency_code"},  # Renamed for clarity
            "count": {"$sum": 1},
            "all_tags": {"$push": "$tags"}
        }},
        {"$project": {
            "emergency_types": 1,
            "danger_level": {
                "$cond": [
                    {"$eq": ["$count", 0]},
                    0,  # Default value if count is 0
                    {"$divide": ["$total_danger_sum", "$count"]}
                ]
            },
            "tags": {
                "$reduce": {
                    "input": "$all_tags",
                    "initialValue": [],
                    "in": {"$setUnion": ["$$value", "$$this"]}
                }
            }
        }}
    ]

    result = next(self.aggregate(pipeline), {
        "emergency_types": [],
        "danger_level": 0,
        "tags": []
    })
    
    # Ensure danger_level is never None
    result["danger_level"] = result.get("danger_level", 0)
    
    return result



resqAlerts = AlertManager(collection_name="resq_alerts")
resqEmergency = EmergencyTypeManager(collection_name="resq_alert_config")

resqAlerts.create_indexes([
    ( "location.coordinates", "2dsphere" ),
    ("team_status", -1),
    ("avg_danger", -1),
    ("tags", 1),  
    ("last_updated", -1)  
])
