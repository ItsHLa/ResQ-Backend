from datetime import datetime

from enum import Enum
from profiles.models import profiles
from bson import ObjectId
from mongo_utils.pymongo_manager import PyMongoManager
from .resq_report_model  import resqReports
from .emergency_type_models  import resqEmergency

class TeamStatus(Enum):
    TEAM_HANDLED_SITE = 0.0
    TEAM_ON_SITE = 1.0
    TEAM_NEED_BACKUP = 2.0
    NO_TEAM_ON_SITE = 3.0
    def __init__(self, code):
        self.code = code
        
    @property
    def formate_name(self):
        return self.name.replace("_", " ").title() 

class AlertManager(PyMongoManager):
    
    def is_in_list(self, list1, list2):
        print(set(list1) & set(list2))
        return bool(set(list1) & set(list2))

    def categorize_situation(self, tags):
   
        emergency_levels = {
        3: "Critical",
        2: "Moderate",
        1: "Low",
        0: "Safe"}

        for level in sorted(emergency_levels.keys(), reverse=True):
            emergency_tags = resqEmergency.get_emergency_type_by_code(level)
            print(emergency_tags)
            print(tags)
            if self.is_in_list(emergency_tags, tags):
                return emergency_levels[level]

        return "Unknown"  
            
    def get_alert_info(self, id):
        return self.collection.find_one({"_id" : ObjectId(id)},{
            "id" :1,
            "info" :1,
            "num_members" :1,
            "team" : 1
        })
    
    def create_alert(self, data): 
        damaged_users = resqReports.get_damage_user(id =  data["location"]["_id"])
        avg = resqReports.get_avg(id= data["location"]["_id"]).get("avg_danger", 0)
        rank = (avg* 0.5)  + (damaged_users * 0.3) + (TeamStatus.NO_TEAM_ON_SITE.code * 0.2)
        categorize = self.categorize_situation(data["emergency_type"])
        
        update = {
                "$inc" : {
                    "total_count" : 1,
                    "rank": rank },
                "$addToSet" :{
                    "tags" :{ "$each": data["tags"] }},
                "$set" :{
                    "danger_level" : categorize,
                    "updated_at" : datetime.now()},
                "$setOnInsert" : {
                    "team_status" : TeamStatus.NO_TEAM_ON_SITE.formate_name,
                    "location" : data["location"],
                    "num_members":15,
                    "team": [],
                    }}
        return self.update(
            filter = {"location._id" : data["location"]["_id"]},
            updated_data = update,
            upsert=True)
    
    def update_team_status(self, data):
        action=TeamStatus[data["status"].upper().replace(" ","_")]
        query , updated_data, upsert=None,None,True
        if(action ==TeamStatus.TEAM_HANDLED_SITE):
            query , updated_data = self._mark_as_handled(data)
        if(action ==TeamStatus.TEAM_NEED_BACKUP):
            query , updated_data = self._request_assistance(data)
        if(action ==TeamStatus.TEAM_ON_SITE):
            query , updated_data = self._add_team_member(data)
            upsert = False
        return self.update(query,updated_data,upsert)
    
    def _add_team_member(self, data):
        skills = profiles.get_skills(data["user"])
        query= {
               "_id":ObjectId(data["id"]),
               "team.user": {"$ne":data["user"]},
               "$expr":{"$lt":[{"$size":"$team"},"$num_members"]}}
        data= {
            "$inc" : {"rank" : -0.4},
            "$set" : {
            
            "team_status" :TeamStatus.TEAM_ON_SITE.formate_name},
                "$addToSet" : {
                   "team":
                       {"user":data["user"],
                        "role":skills,
                        "joined_at": datetime.now()}}}
        return query,data
    
    def _request_assistance(self, data):
        query = {"_id" : ObjectId(data["id"])}
        data = {
            "$inc":{
                "num_members":15
                },
            "$mul":{ 
                "rank" : TeamStatus.TEAM_NEED_BACKUP.code,
                
        },
            "$set":{
                "team_status" : TeamStatus.TEAM_NEED_BACKUP.formate_name,}}
               
        return query,data
        
    def _mark_as_handled(self, data):
        print(data)
        query = {"_id" : ObjectId(data["id"])}
        data = {"$set":{
            "tags" : [],
            "team_status" :TeamStatus.TEAM_ON_SITE.formate_name,
            "rank": TeamStatus.TEAM_HANDLED_SITE.code,
            "danger_level":"Under Control"}}
        return query,data
        
    def get_nearby_alerts(self, skills, coordinates, max_distance=5000, limit=50):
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
            "$sort": {
                "rank": -1,
                "distance": 1,
                "member_count": 1, 
            }
        },
        {
            "$project": {
                "_id": 1,
                "team_status": 1,
                "distance": 1,
                "location" :1,
                "danger_level" : 1,
                "tags": 1,
                "updated_at":1
            }
        }
    ]
        
        return  self.aggregate(pipeline)


resqAlerts = AlertManager(collection_name="resq_alerts")

resqAlerts.create_indexes([
    ( "coordinates", "2dsphere" ), 
    ("team_status", -1),
    ("avg_danger", -1),
    ("tags", 1),  
    ("last_updated", -1)  
])